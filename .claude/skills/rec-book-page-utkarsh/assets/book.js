(function(){
  "use strict";
  // ---- step-through stories ----
  document.querySelectorAll(".story").forEach(function(st){
    var frames = st.querySelectorAll(".frame");
    var dots = st.querySelector(".dots");
    var prev = st.querySelector(".prev"), next = st.querySelector(".next");
    var all = st.querySelector(".showall");
    var i = 0;
    frames.forEach(function(_, k){
      var b = document.createElement("button");
      b.type = "button"; b.setAttribute("aria-label", "Step " + (k+1));
      b.addEventListener("click", function(){ go(k); });
      dots.appendChild(b);
    });
    function go(k){
      i = Math.max(0, Math.min(frames.length-1, k));
      frames.forEach(function(f, j){ f.classList.toggle("on", j===i); });
      dots.querySelectorAll("button").forEach(function(d, j){ d.classList.toggle("on", j===i); });
      prev.disabled = i===0; next.disabled = i===frames.length-1;
    }
    prev.addEventListener("click", function(){ go(i-1); });
    next.addEventListener("click", function(){ go(i+1); });
    all.addEventListener("change", function(){ st.classList.toggle("all", all.checked); });
    st.addEventListener("keydown", function(e){
      if (e.target.tagName === "INPUT") return;
      if (e.key === "ArrowRight"){ go(i+1); e.preventDefault(); }
      if (e.key === "ArrowLeft"){ go(i-1); e.preventDefault(); }
    });
    go(0);
  });

  // ---- by-hand: trace precedents ----
  function lit(cell, on){
    var ids = (cell.getAttribute("data-src") || "").split(" ");
    ids.forEach(function(id){ var c = document.getElementById(id); if (c) c.classList.toggle("src", on); });
  }
  document.querySelectorAll("td[data-src]").forEach(function(td){
    td.tabIndex = 0;
    ["mouseenter","focus"].forEach(function(ev){ td.addEventListener(ev, function(){ lit(td, true); }); });
    ["mouseleave","blur"].forEach(function(ev){ td.addEventListener(ev, function(){ lit(td, false); }); });
  });


  // ---- TOC highlight (no history writes; safe in sandboxed srcdoc) ----
  var links = Array.prototype.slice.call(document.querySelectorAll("nav.toc a[href^='#']"));
  if ("IntersectionObserver" in window && links.length){
    var map = {};
    links.forEach(function(a){ map[a.getAttribute("href").slice(1)] = a; });
    var io = new IntersectionObserver(function(es){
      es.forEach(function(e){
        if (e.isIntersecting && map[e.target.id]){
          links.forEach(function(a){ a.classList.remove("on"); });
          map[e.target.id].classList.add("on");
        }
      });
    }, {rootMargin: "-10% 0px -80% 0px"});
    Object.keys(map).forEach(function(id){ var el = document.getElementById(id); if (el) io.observe(el); });
  }

  // ---- KaTeX (optional; raw TeX stays visible if it fails) ----
  function tex(){
    if (!window.katex) return;
    document.querySelectorAll(".eq .eq-raw, .tx").forEach(function(el){
      try {
        var src = el.getAttribute("data-tex") || el.textContent;
        var span = document.createElement("span");
        window.katex.render(src, span, {displayMode: el.classList.contains("eq-raw"), throwOnError: true});
        el.replaceWith(span);
      } catch(e) { /* leave raw TeX */ }
    });
  }
  if (window.katex) tex(); else window.addEventListener("load", tex);

  // ---- deep link on load, guarded for about:srcdoc ----
  try {
    if (location.protocol !== "about:" && location.hash){
      var el = document.getElementById(location.hash.slice(1));
      if (el) el.scrollIntoView();
    }
  } catch(e) {}
})();
