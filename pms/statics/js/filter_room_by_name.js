document.addEventListener("DOMContentLoaded", function () {

    const input = document.querySelector('input[name="room_name_filter"]');
    const container = document.getElementById("rooms-container");

    if (!input) return;

    let timeout = null;

    input.addEventListener("input", function () {
        clearTimeout(timeout);
        timeout = setTimeout(() => {

            const value = input.value.trim();

            fetch(`/api/rooms/?name=${encodeURIComponent(value)}`)
                .then(res => res.text())
                .then(html => {
                    container.html = '';
                    container.innerHTML = html;
                })
                .catch(error => {
                    console.error("Error en la petición:", error);
                });

        }, 400);

    });

});