from django.contrib import admin
from .models import Poster, Product

@admin.register(Poster)
class PosterAdmin(admin.ModelAdmin):
    list_display = ('title','created_at',)
    search_fields = ('title', 'description', )
    list_filter = ('created_at',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)