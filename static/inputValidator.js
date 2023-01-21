/* 
This script disables a button or another input based on the text and regex provided to a different input

Usage: 

The input field you want to validate must have a class of 'validated-input'.
It must also have a data-pattern which is a valid regex pattern. Invalid patterns will break your page.
It must also have a data-target which is the classname of the button/input you want to disable. 

The button/input to be disabled must have a class name thesame as the value in the data-target above

*/

// Get all the input fields that need to be validated
const inputFields = Array.from(document.querySelectorAll('.validated-input'));


// Map every single input field to the function,
inputFields.map((input) => {
    const pattern = new RegExp(input.dataset.pattern, 'i');
    const currentAttributes = input.getAttribute('class');
    const disabledButton = document.querySelector(`.${input.dataset.target}`);

    ['focusout', 'keyup'].map((event) => {
    input.addEventListener(event, validator );
    function validator()  {
        let val = input.value;
        const myArray = pattern.exec(val);
        if (myArray) {
            disabledButton.removeAttribute('disabled');
            input.removeAttribute('class', + ' is-invalid');
            input.setAttribute('class', currentAttributes + ' is-valid');
        }
        else {
            input.setAttribute('class', currentAttributes + ' is-invalid');
            console.log(input);
            disabledButton.setAttribute('disabled', true);
    
        }
    
    }});
})

