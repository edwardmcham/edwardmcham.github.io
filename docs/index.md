---
title: Edward McHam, Senior Technical Writer
template: home.html
description: "Edward (Eddie) McHam is a Senior Technical Writer and Documentation Engineer."
icon: lucide/home
hide: [navigation, toc]
---

<section class="hero-c" aria-label="Introduction">
  <canvas class="hero-c__sky" aria-hidden="true"></canvas>
  <div class="hero-c__speed" role="group" aria-label="Animation speed">
    <button type="button" data-speed="0" aria-pressed="false" aria-label="Pause" title="Pause">{{ icon_svg("lucide/pause") }}</button>
    <button type="button" data-speed="0.5" aria-pressed="false" aria-label="slow" title="Slow">0.5×</button>
    <button type="button" data-speed="1" aria-pressed="false" aria-label="normal speed" title="Normal speed">1×</button>
    <button type="button" data-speed="2" aria-pressed="true" aria-label="fast" title="Fast">2×</button>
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
        <a class="md-button md-button--primary" href="assets/RESUME_EDWARD_McHAM_Senior_Technical_Writer_Documentation_Engineer.pdf" title="Print PDF resume" aria-label="Print PDF resume" data-goatcounter-click="resume-pdf" data-goatcounter-title="Download PDF resume »"><span class="hero-c__print">{{ icon_svg("lucide/printer") }}</span> PDF Resume »</a>
      </p>
      <div class="hero-c__social">
        {{ social_icons_html() }}
      </div>
    </div>
    <aside class="hero-c__posts" aria-labelledby="latest-posts">
      <div class="hero-c__box">
        <div class="hero-c__head">
          <h2 id="latest-posts">Latest posts</h2>
          <a class="m-only" href="blog/index.md">All posts »</a>
        </div>
        {{ recent_posts(3) }}
      </div>
      <a class="md-button d-only" href="blog/index.md">View all posts »</a>
    </aside>
  </div>
</section>

<section class="cards-c" aria-label="Portfolio">
  <p class="cards-c__all">
    <a class="md-button d-only" href="portfolio/index.md">View full portfolio »</a>
    <a class="m-only" href="portfolio/index.md">View full portfolio »</a>
  </p>
  <div class="cards-c__grid">
    {{ portfolio_cards() }}
  </div>
</section>