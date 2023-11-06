
document.addEventListener("DOMContentLoaded", function() {
    // Highlight the active page link in the navbar
    let links = document.querySelectorAll("nav a");
    links.forEach(link => {
        if (link.href === window.location.href) {
            link.classList.add("active");
        }
    });
});
