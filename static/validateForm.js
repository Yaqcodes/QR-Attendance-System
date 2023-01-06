function validateForm(formName, exclusion) {
    /* 
        This function validates an input form ensuring that no field is left empty excluding, `exclusion`
    */
   // ignore the last form element because it is a button
    for (let i = 0; i < (document.forms[formName].length - 1); i++){
        if (document.forms[formName][i].name != `${exclusion}`){
            if (document.forms[formName][i].value == "") {
                alert(`${document.forms[formName][i].name} must be filled out`);
                return false;
            }
        }
    }
}