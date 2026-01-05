document.addEventListener("DOMContentLoaded", () => {
    const searchBox = document.getElementById("searchBox");
    const tiles = document.querySelectorAll(".poster-tile");

    if (!searchBox) return;

    searchBox.addEventListener("input", () => {
        const query = searchBox.value.toLowerCase().trim();

        tiles.forEach(tile => {
            const title = tile.dataset.title || "";
            tile.style.display = title.includes(query) ? "flex" : "none";
        });
    });
});
