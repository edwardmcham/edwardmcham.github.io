/* Shows a notice when this site runs on an address that isn't Edward McHam's.
   It only adds a banner: no redirects, no tracking, no network requests. */
(() => {
  const HOME = "https://emcham.io/";
  const host = location.hostname.replace(/\.$/, "");
  const mine = ["emcham.io", "www.emcham.io", "edwardmcham.github.io", "localhost", "127.0.0.1", "0.0.0.0", "[::1]", ""];
  // Archives, search caches and translation services show the real site on their own address.
  const services = ["archive.org", "archive.ph", "archive.today", "archive.is", "googleusercontent.com",
    "translate.goog", "microsofttranslator.com", "translate.yandex.net", "bing.com"
  ];
  const known = mine.includes(host) || services.some(s => host === s || host.endsWith("." + s));
  if (known) return;

  const show = () => {
    const bar = document.createElement("div");
    bar.setAttribute("role", "note");
    bar.style.cssText = "all:initial;display:block;box-sizing:border-box;width:100%;padding:12px 16px;" +
      "background:#8b0000;color:#fff;font:600 16px/1.4 sans-serif;text-align:center";
    const link = document.createElement("a");
    link.href = HOME;
    link.textContent = "emcham.io";
    link.style.cssText = "color:#fff;text-decoration:underline";
    bar.append("This page was copied from Edward McHam’s site. See the original at ", link, ".");
    document.body.prepend(bar);
  };
  if (document.body) show();
  else addEventListener("DOMContentLoaded", show);
})();