var divLoc  = document.getElementById("location");
var divAcc  = document.getElementById("accuracy");
function getLocation() {
  if (navigator.geolocation) {
    navigator.geolocation.watchPosition(showPosition, showError, options);
  } else {
    divLoc.value = "The Browser Does not Support Geolocation";
  }
}

function showPosition(position) {
  divLoc.value = position.coords.latitude + ", " + position.coords.longitude;
  divAcc.innerHTML = "Accuracy: " + position.coords.accuracy.toFixed(2) + "m";
}

function showError(error) {
  if(error.PERMISSION_DENIED){
      divLoc.value = "The User have denied the request for Geolocation.";
  }
}

const options = {
  enableHighAccuracy: true,
  maximumAge: 0,
  timeout: 90000
};

getLocation();
