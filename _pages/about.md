---
layout: about
title: about
permalink: /
subtitle: <a href='https://www.fh-aachen.de/forschung/institute/ifb/'>FH Aachen University of Applied Sciences, Institute for Bioengineering</a>.


profile:
  align: right
  image: atak_pic.jpg
  image_circular: false # crops the image to make it circular
  more_info: >
    <p>tepecik@fh-aachen.de</p>
    <p>Heinrich Mußmann Straße 1</p>
    <p>Jülich 52428 Germany</p>
    

selected_papers: true # includes a list of papers marked as "selected={true}"
social: true # includes social icons at the bottom of the page

announcements:
  enabled: false # includes a list of news items
  scrollable: true # adds a vertical scroll bar if there are more than 3 news items
  limit: 5 # leave blank to include all the news in the `_news` folder

latest_posts:
  enabled: false
  scrollable: true # adds a vertical scroll bar if there are more than 3 new posts items
  limit: 3 # leave blank to include all the blog posts

images:
  slider: true # loads the slider library used by the slideshow below

# Photos rotating on the main page, in this order. Files go in assets/img/gallery/.
# Photos are cropped to 4:3. "alt" describes the photo for screen readers; "caption" is shown below it.
slideshow:
  - file: neumayer-station.jpg
    alt: Atakan Tepecik in a red polar jacket in front of Neumayer Station III
    caption: In front of Neumayer Station III, Antarctica
  - file: astrobiolab.jpg
    alt: Atakan Tepecik holding an Institute for Bioengineering sign behind the AstroBioLab cases and a laptop
    caption: With the AstroBioLab
  - file: shovelling-snow.jpg
    alt: Atakan Tepecik in a red polar suit shovelling snow, with an ice axe in the foreground
    caption: Shovelling snow
---
I work as a scientific researcher at FH Aachen with a background in engineering and lab instrumentation, working as a group leader for AstroBioLab in the [TRIPLE](https://triple-project.net/) project. AstroBioLab is a multimodal robust surface field instrument to detect biosignatures in subglacial water - a test platform for the kind of access mission that icy moons like Europa and Enceladus will eventually require. My work spans from mechanical design, wet-lab work, data analysis to polar field deployment.

### Life-detection instrumentation

The AstroBioLab is a compact laboratory built to look for signs of life in water. Within the TRIPLE project I am responsible for its design, integration and scientific operation - deciding which measurements are worth carrying when mass, power and volume are all severely constrained. The difficult part is rarely detecting a signal. It is establishing that what you detected came from the environment and not from the instrument that went in with it.

{% if page.slideshow.size > 0 %}
<div style="clear: both; margin: 2rem 0;">
<swiper-container loop="true" autoplay-delay="5000" autoplay-disable-on-interaction="false" autoplay-pause-on-mouse-enter="true" keyboard="true" navigation="true" pagination="true" pagination-clickable="true">
{%- for photo in page.slideshow %}
<swiper-slide>
<figure style="margin: 0;">
<img src="{{ photo.file | prepend: '/assets/img/gallery/' | relative_url }}" alt="{{ photo.alt | escape }}" class="rounded" style="display: block; width: 100%; aspect-ratio: 4 / 3; object-fit: cover;">
<figcaption class="caption" style="min-height: 1.5em; margin: 0.5rem 0 2rem;">{{ photo.caption | escape }}</figcaption>
</figure>
</swiper-slide>
{%- endfor %}
</swiper-container>
</div>
{% endif %}

### Habitability of ocean worlds

Beneath the ice shells of Europa and Enceladus there is liquid water, and with it, chemistry that could support life. Our work on habitability assessment asks what a mission would have to measure to make that judgement, and what conclusions those measurements would support. This is where instrumentation meets science: requirements written at the beginning of the project determine which questions are still answerable after years, when the probe is already under the ice.

### Field deployment and planetary protection

Antarctica's subglacial lakes are the closest analogues we have to an ice-covered ocean, which makes polar fieldwork the only serious test of this hardware. Preparing a deployment to Antarctica means solving problems that never appear in a lab: cold, logistics, power, no second attempt. It also means treating contamination as a design constraint - the cleanliness standards that protect a subglacial lake from us are the same ones that will protect Enceladus.

