document.addEventListener('DOMContentLoaded', function() {
    const idTypeSelect = document.getElementById('id_type_piece_identite');
    const idNumberInput = document.getElementById('id_numero_piece_identite');

    const formats = {
        'Passeport': 9,
        'Carte d\'identité': 11,
        'Carte E-ID': 12,
        'Carte d\'électeur': 11
    };

    function updateInputLength() {
        const selectedValue = idTypeSelect.value;
        const maxLength = formats[selectedValue] || null;

        if (maxLength) {
            idNumberInput.setAttribute('maxlength', maxLength);
            idNumberInput.placeholder = `Entrer un numéro de ${selectedValue} (${maxLength} caractères)`;
        } else {
            idNumberInput.removeAttribute('maxlength');
            idNumberInput.placeholder = `Entrer un numéro de pièce d'identité`;
        }
    }

    // Mettre à jour la contrainte au chargement de la page
    updateInputLength();

    // Mettre à jour la contrainte à chaque changement
    idTypeSelect.addEventListener('change', updateInputLength);
});