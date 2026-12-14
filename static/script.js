document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("studentSearch");
    const studentTable = document.getElementById("studentTable");

    if (searchInput && studentTable) {

        searchInput.addEventListener("input", function () {

            const searchValue = this.value.toLowerCase();
            const rows = studentTable.querySelectorAll("tbody tr");

            rows.forEach(function (row) {

                const rowText = row.innerText.toLowerCase();

                if (rowText.includes(searchValue)) {
                    row.style.display = "";
                } else {
                    row.style.display = "none";
                }

            });
        });
    }
});
