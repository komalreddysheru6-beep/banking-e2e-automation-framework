(() => {
    const wallpapers = [
        "wallpapers/arthur_03.jpg",
        "wallpapers/arthur_04.jpg",
        "wallpapers/arthur_05.jpg",
        "wallpapers/arthur_06.png"
    ];

    let current = Math.floor(
        Math.random() * wallpapers.length
    );

    let active = 0;

    const layers = [0, 1].map(() => {
        const layer = document.createElement("div");
        layer.className = "rdr2-wallpaper";
        document.body.prepend(layer);
        return layer;
    });

    function showWallpaper(index) {
        const next = 1 - active;
        const image = new Image();

        image.onload = () => {
            layers[next].style.backgroundImage =
                `url("${wallpapers[index]}")`;

            layers[next].classList.add("active");
            layers[active].classList.remove("active");

            active = next;
        };

        image.src = wallpapers[index];
    }

    showWallpaper(current);

    setInterval(() => {
        current = (current + 1) % wallpapers.length;
        showWallpaper(current);
    }, 10000);

})();
