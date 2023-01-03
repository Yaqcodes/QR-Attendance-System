function validateForm(formName) {
    for (let i = 0; i < (document.forms[formName].length - 1); i++){
        if (document.forms[formName][i].value == "") {
        alert(`${document.forms[formName][i].name} must be filled out`);
        return false;
        }
    }
}