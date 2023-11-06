
// Utility function to show or hide the loading spinner
function showLoadingSpinner(show = true) {
    let spinner = document.getElementById("loading-spinner");
    if (show) {
        spinner.classList.remove("spinner-hidden");
        spinner.classList.add("spinner-visible");
    } else {
        spinner.classList.remove("spinner-visible");
        spinner.classList.add("spinner-hidden");
    }
}
