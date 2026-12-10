(function(){
  "use strict";
  document.querySelectorAll(".story").forEach(function(st){
    var frames = st.querySelectorAll(".frame"), dots = st.querySelector(".dots");
    var prev = st.querySelector(".prev"), next = st.querySelector(".next"), all = st.querySelector(".showall");
    var i = 0;
    frames.forEach(function(_, k){
      var b = document.createElement("button"); b.type = "button";
      b.setAttribute("aria-label", "Step " + (k+1));
      b.addEventListener("click", function(){ go(k); }); dots.appendChild(b);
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
      if (e.key === "ArrowRight"){ go(i+1); e.preventDefault(); }
      if (e.key === "ArrowLeft"){ go(i-1); e.preventDefault(); }
    });
    go(0);
  });
  function tex(){
    if (!window.katex) return;
    document.querySelectorAll(".eq .eq-raw").forEach(function(el){
      try {
        var span = document.createElement("span");
        window.katex.render(el.getAttribute("data-tex"), span, {displayMode: true, throwOnError: true});
        el.replaceWith(span);
      } catch(e) { /* raw TeX stays visible */ }
    });
  }
  if (window.katex) tex(); else window.addEventListener("load", tex);
})();
