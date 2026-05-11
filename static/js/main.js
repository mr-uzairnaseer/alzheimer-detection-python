document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.querySelector('.file-input');
    const fileMsg = document.querySelector('.file-msg');

    if (fileInput) {
        fileInput.addEventListener('change', function() {
            if (this.files && this.files.length > 0) {
                fileMsg.textContent = `Selected: ${this.files[0].name}`;
                fileMsg.style.color = '#34d399';
            } else {
                fileMsg.textContent = 'Drag and drop or click to upload MRI image (.png, .jpg, .jpeg)';
                fileMsg.style.color = '#94a3b8';
            }
        });
    }
});
