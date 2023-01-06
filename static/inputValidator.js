// Get all the input fields that need to be validated
const inputFields = Array.from(document.querySelectorAll('.validated-input'));


// Map every single input field to the function,
inputFields.map((input) => {
    const pattern = new RegExp(input.dataset.pattern, 'i');
    const currentAttributes = input.getAttribute('class');
    const disabledButton = document.querySelector(`.${input.dataset.target}`);
    input.addEventListener('keyup', () => {
        console.log('reaching');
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

    });
})