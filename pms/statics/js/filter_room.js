
const searchInput = document.getElementById("room-search");
const container = document.getElementById("room-list-container");
let timeout = null;

searchInput.addEventListener("input", function () {
  clearTimeout(timeout);

  timeout = setTimeout(() => {
    // trim() delete unnecessary whitespaces
    const query = searchInput.value.trim();

    // Prevent unnecessary requests
    if (query.length > 0 && query.length < 4) {
      return;
    }
    
    fetch(`?q=${query}`)
      .then((response) => response.text())
      .then((html) => {
        // Parse the received HTML text into a virtual document
        const parser = new DOMParser();
        const doc = parser.parseFromString(html, "text/html");

        // Extract ONLY the content from the room list container
        const newContent = doc.getElementById(
          "room-list-container",
        ).innerHTML;

        // Update the UI 
        container.innerHTML = newContent;

        // Update URL with rooms filtered 
        const newURL = query ? `?q=${query}` : window.location.pathname;
        window.history.replaceState(null, "", newURL);
      });
  }, 300);
});
