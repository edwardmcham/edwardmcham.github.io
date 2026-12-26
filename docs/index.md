---
template: home.html
icon: lucide/home
hide: [navigation, toc]
---

<section class="hero-c" aria-label="Introduction">
  <canvas class="hero-c__sky" aria-hidden="true"></canvas>
  <div class="hero-c__speed" role="group" aria-label="Animation speed">
    <button type="button" data-speed="0" aria-pressed="false">Pause</button>
    <button type="button" data-speed="0.5" aria-pressed="false">0.5×</button>
    <button type="button" data-speed="1" aria-pressed="false">1×</button>
    <button type="button" data-speed="2" aria-pressed="true">2×</button>
  </div>
  <div class="hero-c__in">
    <div class="hero-c__me">
      <div class="hero-c__orbit">
        <img class="hero-c__boy" src="assets/images/earth-boy-on-moon.webp" alt="Boy on the moon">
        <span class="hero-c__tint" aria-hidden="true"></span>
        <span class="hero-c__ring" aria-hidden="true"></span>
      </div>
      <h1>EDWARD McHAM</h1>
      <p class="hero-c__sum">Senior Technical Writer / Documentation Engineer who enjoys using AI to automate and streamline information architecture workflows and enhance user experience.</p>
      <p class="hero-c__cta">
        <a class="md-button md-button--primary" href="assets/RESUME_EDWARD_McHAM_Senior_Technical_Writer_Documentation_Engineer.pdf" data-goatcounter-click="resume-pdf">Resume (PDF)</a>
        <a class="md-button" href="mailto:{{ config.extra.site_author_email }}" data-goatcounter-click="collaborate">Collaborate</a>
      </p>
      <div class="hero-c__social">
        {{ social_icons_html() }}
      </div>
    </div>
    <aside class="hero-c__posts" aria-labelledby="latest-posts">
      <div class="hero-c__box">
        <div class="hero-c__head">
          <h2 id="latest-posts">Latest posts</h2>
          <a class="m-only" href="blog.md">All posts »</a>
        </div>
        {{ recent_posts(3) }}
      </div>
      <a class="md-button d-only" href="blog.md">View all posts »</a>
    </aside>
  </div>
</section>

<section class="cards-c" aria-label="Portfolio">
  <p class="cards-c__all">
    <a class="md-button d-only" href="portfolio.md">View full portfolio »</a>
    <a class="m-only" href="portfolio.md">View full portfolio »</a>
  </p>
  <div class="cards-c__grid">
    <article class="card-c">
      <img src="assets/images/hero/chess-set.png" alt="" loading="lazy">
      <div class="card-c__body">
        <h2>Chess Smackdown Rule Book</h2>
        <p>A rules reference for a custom chess variant, single-sourced in MadCap Flare to an HTML5 site and a PDF.</p>
        <p class="card-c__links">
          <a href="https://edwardmcham.github.io/ChessSmackdown/help/Content/Chess%20Smackdown%20%E2%80%94%20Players%20Guide.htm">HTML5</a>
          <a href="https://edwardmcham.github.io/ChessSmackdown/help/Content/Resources/PrintPDF/ChessSmackdownPlayersGuide.pdf">PDF</a>
          <a href="https://github.com/edwardmcham/ChessSmackdown">GitHub</a>
        </p>
      </div>
    </article>
    <article class="card-c">
      <div class="card-c__soon">{{ icon_svg("lucide/calendar-clock") }}Coming soon</div>
      <div class="card-c__body">
        <h2>emcham.io Developer Guide</h2>
        <p>How this site is built and maintained, from its themes and custom macros to deployment with GitHub Actions.</p>
      </div>
    </article>
    <article class="card-c">
      <div class="card-c__soon">{{ icon_svg("lucide/pencil") }}In progress</div>
      <div class="card-c__body">
        <h2>New Life Church Website Redesign</h2>
        <p>A team project to move a church website from WordPress to Astro and Markdown, in English, Russian, and Ukrainian.</p>
      </div>
    </article>
  </div>
</section>