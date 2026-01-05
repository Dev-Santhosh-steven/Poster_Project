import pandas as pd
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Poster
from .forms import CSVUploadForm, PosterForm, RegisterForm, LoginForm, ProductForm
from .utils.twilio_whatsapp import send_whatsapp_message

from PIL import Image, ImageDraw, ImageFont
import io, os
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.contrib.auth.models import User


def login_view(request):
    """Custom login view with toast success/error messages"""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                auth_login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('posters:poster_list')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'posters/login.html', {'form': form})


@login_required
def logout_view(request):
    """Logout view with toast message"""
    auth_logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('posters:poster_list')



def register(request):
    debug_messages = []

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            messages.success(request, "Registration successful! Please log in.")
            return redirect(f"/login/?username={user.username}")

        else:
            for field, errors in form.errors.items():
                for error in errors:
                    debug_messages.append({'type': 'error', 'text': error})

    else:
        form = RegisterForm()

    return render(request, 'registration/register.html', {
        'form': form,
        'debug_messages': debug_messages
    })



# ---------------------------
# POSTER CRUD
# ---------------------------

def poster_list(request):
    posters = Poster.objects.all()
    return render(request, 'posters/poster_list.html', {'posters': posters})


def poster_detail(request, pk):
    poster = get_object_or_404(Poster, pk=pk)
    return render(request, 'posters/poster_detail.html', {'poster': poster})


@login_required
def poster_create(request):
    if request.method == 'POST':
        form = PosterForm(request.POST, request.FILES)
        if form.is_valid():
            poster = form.save(commit=False)
            poster.author = request.user
            poster.save()
            messages.success(request, "Poster created successfully!")
            return redirect('posters:poster_list')
        else:
            print(form.errors)
            messages.error(request, "Error creating poster. Please check your input.")
    else:
        form = PosterForm()
    return render(request, 'posters/poster_form.html', {'form': form})

@login_required
def add_product(request):
    form = ProductForm(request. POST or None)
    if form.is_valid():
        form.save()
        return redirect('posters:poster_create')
    
    return render(request, 'posters/add_product.html', {'form':form})


# ---------------------------
# CSV UPLOAD + POSTER GENERATION
# ---------------------------

def upload_csv(request):
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['csv_file']

            try:
                df = pd.read_csv(csv_file)
                required_columns = ["Name", "Address", "Contact", "WhatsApp"]

                for col in required_columns:
                    if col not in df.columns:
                        messages.error(request, f"Missing required column: {col}")
                        return redirect('posters:upload_csv')

                contacts = df[required_columns].dropna().to_dict(orient="records")

                footer_color = request.POST.get("footer_color", "#000000")
                font_color = request.POST.get("font_color", "#FFFFFF")
                caption_text = request.POST.get("caption_text", "Here is your personalized poster!")

                request.session['contacts'] = contacts
                request.session['footer_color'] = footer_color
                request.session['font_color'] = font_color
                request.session['caption_text'] = caption_text

                posters = Poster.objects.all()
                return render(request, 'posters/select_poster.html', {
                    'posters': posters,
                    'numbers_count': len(contacts)
                })

            except Exception as e:
                messages.error(request, f"Failed to read CSV: {e}")
                return redirect('posters:upload_csv')
    else:
        form = CSVUploadForm()

    return render(request, 'posters/upload_csv.html', {'form': form})


def select_poster(request):
    if request.method == 'POST':
        poster_id = request.POST.get('poster_id')
        contacts = request.session.get('contacts', [])
        footer_color = request.session.get('footer_color', "#000000")
        font_color = request.session.get('font_color', "#FFFFFF")
        caption_text = request.session.get('caption_text', "Here is your personalized poster!")

        if not contacts:
            messages.error(request, "No contact data found. Please upload the CSV again.")
            return redirect('posters:upload_csv')

        try:
            poster = Poster.objects.get(id=poster_id)
        except Poster.DoesNotExist:
            messages.error(request, "Selected poster not found.")
            return redirect('posters:upload_csv')

        poster_path = poster.image.path
        success, failed = 0, 0

        for person in contacts:
            try:
                name = str(person.get("Name", "")).strip()
                address = str(person.get("Address", "")).strip()
                contact = str(person.get("Contact", "")).strip()
                number = str(person.get("WhatsApp", "")).strip()

                # ✅ Normalize number
                if not number.startswith("+"):
                    number = f"+{number}" if number.startswith("91") else f"+91{number}"

                # --- Load poster image ---
                original = Image.open(poster_path).convert("RGB")
                width, height = original.size

                # --- Font setup ---
                font_path = os.path.join(os.path.dirname(__file__), "fonts", "arial.ttf")
                if not os.path.exists(font_path):
                    font_path = "C:/Windows/Fonts/arial.ttf"

                def make_font(size):
                    return ImageFont.truetype(font_path, size)

                dummy_draw = ImageDraw.Draw(Image.new("RGB", (width, 1000)))
                footer_height = 500
                max_text_width = width - 120
                min_font_size = 18

                # --- Text wrapping helper ---
                def wrap_text(text, font):
                    words, lines, current = text.split(), [], ""
                    for word in words:
                        test_line = f"{current} {word}".strip()
                        bbox = dummy_draw.textbbox((0, 0), test_line, font=font)
                        if bbox[2] - bbox[0] <= max_text_width:
                            current = test_line
                        else:
                            if current:
                                lines.append(current)
                            current = word
                    if current:
                        lines.append(current)
                    return lines

                # --- Calculate dynamic font sizes ---
                def calculate_font_sizes(name, address, contact):
                    base_name_size = 70
                    base_text_size = 45
                    shrink_step = 2

                    while base_text_size >= min_font_size:
                        name_font = make_font(base_name_size)
                        text_font = make_font(base_text_size)

                        name_lines = wrap_text(name.upper(), name_font)
                        addr_lines = wrap_text(address, text_font)
                        cont_lines = wrap_text(contact, text_font)

                        all_lines = [(line, name_font) for line in name_lines] + \
                                    [(line, text_font) for line in addr_lines + cont_lines]

                        total_height = sum(dummy_draw.textbbox((0, 0), l, font=f)[3] + 8 for l, f in all_lines)

                        if total_height <= 500 - 60:
                            return name_font, text_font

                        base_name_size -= shrink_step
                        base_text_size -= shrink_step

                    return make_font(min_font_size + 2), make_font(min_font_size)

                def calculate_line_spacing(name, address, contact):
                    total_length = len(name) + len(address) + len(contact)
                    if total_length > 180:
                        return 5
                    elif total_length > 100:
                        return 8
                    else:
                        return 12

                name_font, text_font = calculate_font_sizes(name, address, contact)
                spacing = calculate_line_spacing(name, address, contact)

                new_height = height + 500
                result = Image.new("RGB", (width, new_height), footer_color)
                result.paste(original, (0, 0))
                draw = ImageDraw.Draw(result)

                name_lines = wrap_text(name.upper(), name_font)
                addr_lines = wrap_text(address, text_font)
                cont_lines = wrap_text(contact, text_font)
                all_lines = [(line, name_font) for line in name_lines] + \
                            [(line, text_font) for line in addr_lines + cont_lines]

                total_text_height = sum(dummy_draw.textbbox((0, 0), l, font=f)[3] + spacing for l, f in all_lines)
                y = height + (500 - total_text_height) // 2

                for line, font in all_lines:
                    text_w = dummy_draw.textbbox((0, 0), line, font=font)[2]
                    x = (width - text_w) // 2
                    draw.text((x, y), line, font=font, fill=font_color)
                    y += font.getbbox(line)[3] + spacing

                temp_path = f"temp/poster_{name.replace(' ', '_')}.jpg"
                buffer = io.BytesIO()
                result.save(buffer, format="JPEG")
                file_content = ContentFile(buffer.getvalue())
                saved_path = default_storage.save(temp_path, file_content)
                poster_url = request.build_absolute_uri(default_storage.url(saved_path))

                sid, status = send_whatsapp_message(number, caption_text, poster_url)

                if status in ["queued", "sent", "delivered"]:
                    success += 1
                else:
                    failed += 1

            except Exception as e:
                import traceback
                print(f"\n❌ Error sending to {number}: {str(e)}")
                traceback.print_exc()
                failed += 1

        messages.success(request, f"Poster sent to {success}/{len(contacts)} contacts successfully!")
        if failed > 0:
            messages.warning(request, f"{failed} failed to send.")

        request.session.pop('contacts', None)
        return redirect('posters:upload_csv')

    return redirect('posters:upload_csv')


# ---------------------------
# WHATSAPP WEBHOOK
# ---------------------------

@csrf_exempt
def whatsapp_webhook(request):
    if request.method == 'POST':
        print("Incoming message:", request.POST)
        return HttpResponse("Received", status=200)
    return HttpResponse("OK", status=200)
