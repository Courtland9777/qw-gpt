document.addEventListener('DOMContentLoaded', () => {
    // TODO: Make an API call to get the array of file names
    /*
    fetch('/api/files')
        .then(response => response.json())
        .then(fileNames => {
            fileNames.forEach(fileName => {
                addFileToList(fileName);
            });
        })
        .catch(error => {
            console.error('Error fetching the file list:', error);
        });
    */

    // For demonstration purposes, simulate a successful API response
    const fileNames = ['example1.pdf', 'example2.pdf', 'example3.pdf']; // Replace with actual API response data
    fileNames.forEach(fileName => {
        addFileToList(fileName);
    });
});

// Get the button and file input elements
const pdfButton = document.getElementById('add-pdf-button');
const fileInput = document.getElementById('pdf-file-input');

// Event listener for the button click
pdfButton.addEventListener('click', () => {
    // Trigger the file input when the button is clicked
    fileInput.click();
});

fileInput.addEventListener('change', () => {
    const files = fileInput.files; // This is now a FileList object containing all selected files
    const formData = new FormData();

    // Append each file to the FormData object
    for (let i = 0; i < files.length; i++) {
        // The 'files[]' name is used to signify that the server might expect an array of files
        formData.append('files[]', files[i]);
    }

    // TODO: Perform the API call to upload the file collection
    /*
    fetch('/api/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        // On success, add each file name to the list
        for (let i = 0; i < files.length; i++) {
            addFileToList(files[i].name);
        }
        
        // Clear the file input to allow the re-upload of the same files if needed
        fileInput.value = '';
    })
    .catch(error => {
        console.error('Error uploading the files:', error);
    });
    */

    // For demonstration, add file names to the list without uploading
    for (let i = 0; i < files.length; i++) {
        addFileToList(files[i].name);
    }

    // Clear the file input to allow the re-upload of the same files if needed
    fileInput.value = '';
});


// Function to delete an item from the list
function deleteItem(event) {
    const fileName = event.target.dataset.filename;
    
    // TODO: Make an API call to the database to delete the file
    // axios.delete('/api/files/' + fileName)
    // .then(response => {
    //     console.log('File deleted:', fileName);
    // })
    // .catch(error => {
    //     console.error('Error deleting the file:', error);
    // });
    
    // Remove the item from the list in the UI
    var item = event.target.closest('.file-item');
    if (item) {
        item.remove();
    }
}

// Select all delete icons
const deleteIcons = document.querySelectorAll('.delete-icon');

// Attach the event listener to each delete icon
deleteIcons.forEach(icon => {
    icon.addEventListener('click', deleteItem);
});

function addFileToList(fileName) {
    const fileList = document.getElementById('file-list');
    const listItem = document.createElement('li');
    listItem.className = 'file-item';
    listItem.innerHTML = `
        <span class="file-name">${fileName}</span>
        <span class="delete-icon" data-filename="${fileName}">🗑️</span>
    `;
    fileList.appendChild(listItem);

    // Add the event listener to the new delete icon
    const deleteIcon = listItem.querySelector('.delete-icon');
    deleteIcon.addEventListener('click', deleteItem);
}