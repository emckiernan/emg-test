// Phones: the sidebar buttons in the page header did nothing. sphinx-book-theme 1.4 and
// pydata-sphinx-theme 0.20 both attach their open-sidebar handler only to the FIRST
// .primary-toggle / .secondary-toggle on the page, which is a hidden button in the top bar.
// Pass taps on the other (visible) buttons on to that first one.
(function () {
  ["primary-toggle", "secondary-toggle"].forEach(function (cls) {
    var buttons = document.querySelectorAll("." + cls);
    if (buttons.length < 2) return;
    var first = buttons[0];
    Array.prototype.slice.call(buttons, 1).forEach(function (btn) {
      btn.addEventListener("click", function (ev) {
        ev.preventDefault();
        ev.stopPropagation();
        first.click();
      });
    });
  });
})();
