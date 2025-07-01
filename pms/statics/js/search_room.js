Date.prototype.addDays = function (days) {
  var date = new Date(this.valueOf());
  date.setDate(date.getDate() + days);
  return date;
};

function onDateUpdate() {
  const checkinValue = document.querySelector("#id_checkin").value;
  const checkoutValue = document.querySelector("#id_checkout").value;
  const totalDaysElem = document.querySelector("#total-days");

  if (checkinValue && checkoutValue) {
    const date1 = new Date(checkinValue);
    const date2 = new Date(checkoutValue);
    totalDaysElem.innerHTML =
      (date2.getTime() - date1.getTime()) / (1000 * 3600 * 24);
  } else {
    totalDaysElem.innerHTML = "";
  }
}

onDateUpdate()

document.querySelector("#id_checkout").addEventListener("change", (e) => {
  onDateUpdate();
  const guestsInput = document.querySelector("#id_guests");
  if (guestsInput) {
    guestsInput.focus();
  }
});
document.querySelector("#id_checkin").addEventListener("change", (e) => {
  const checkout = document.querySelector("#id_checkout");

  const tomorrow = new Date(e.target.value)
    .addDays(1)
    .toISOString()
    .split("T")[0];
  if (e.target.value > checkout.value) {
    checkout.setAttribute("value", tomorrow);
  }
  onDateUpdate();
  checkout.setAttribute("min", tomorrow);
  checkout.focus();
});
