let searchResponse = document.getElementById("search-response");

function formatQueryResults(queryResults, showSimilarity) {
    // Extract documents, metadatas, and distances from query results
    let documents = queryResults.documents ? queryResults.documents[0] : [];
    let metadatas = queryResults.metadatas ? queryResults.metadatas[0] : [];
    let distances = queryResults.distances ? queryResults.distances[0] : [];

    // Check for mismatched lengths
    if (!(documents.length === metadatas.length && documents.length === distances.length)) {
        console.error("Mismatched lengths for documents, metadatas, and distances lists in queryResults.");
        return [];
    }

    let results = [];
    for (let i = 0; i < documents.length; i++) {
        let doc = documents[i];
        let metadata = metadatas[i];
        let distance = distances[i];

        let source = metadata.source ? metadata.source : "Unknown Source";
        let pageNumber = metadata.page;

        let resultStr = "<div class='result'>";
        resultStr += "<h3>Result " + (i + 1) + "</h3>";
        resultStr += "<p><strong>Source:</strong> " + source + "</p>";
        if (pageNumber) {
            resultStr += "<p><strong>Page:</strong> " + pageNumber + "</p>";
        }
        resultStr += "<p><strong>Content:</strong> " + doc + "</p>";
        if (showSimilarity) {
            resultStr += "<p><strong>Distance:</strong> " + distance + "</p>";
        }
        resultStr += "</div>";
        results.push(resultStr);
    }

    searchResponse.hidden = false;
    return results;
}

// Update the existing event listener for the search button
let searchBtn = document.getElementById("search-btn");
let searchInput = document.getElementById("search-input");
let responseArea = document.getElementById("response-area");

searchBtn.addEventListener("click", function() {
    let inputValue = searchInput.value;
    
    if (inputValue && inputValue.trim() !== "") {
        // Placeholder for AJAX call to backend
        
    showLoadingSpinner(true);  // Show the spinner
    console.log("Making AJAX call with value:", inputValue);
    // Simulate a delay for the AJAX call using setTimeout
    setTimeout(function() {
        showLoadingSpinner(false);  // Hide the spinner after the delay
    }, 2000);  // 2 seconds delay for demonstration purposes
    
        
        // Placeholder response (this will be replaced with an AJAX call to fetch the actual results)
        let placeholderQueryResults = {
            documents: [[inputValue]],
            metadatas: [[{source: "Placeholder Source", page: 1}]],
            distances: [[0.5]]
        };

        let formattedResults = formatQueryResults(placeholderQueryResults, true);
        responseArea.innerHTML = formattedResults.join("");
    } else {
        responseArea.innerHTML = "Please enter a value to search.";
    }
});

var slider = document.getElementById("numberOfQueryResults");
var output = document.getElementById("slider-display-value");

// Display the default slider value
output.innerHTML = slider.value; 

// Update the current slider value (each time you drag the slider handle)
slider.oninput = function() {
  output.innerHTML = this.value;
}
