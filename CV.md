---
layout: page
title: Sangkyu Son
---
{% assign cv = site.data.cv %}
<div align="right">
<a href="{{ site.baseurl }}/files/SangkyuSon_CV.pdf">show CV in pdf</a>
</div>

<br>
{{ cv.profile.title }}, {{ cv.profile.department }}, {{ cv.profile.institution }}<br>
ORCID: [{{ cv.profile.orcid }}](https://orcid.org/{{ cv.profile.orcid }}) &nbsp;|&nbsp; [Google Scholar]({{ cv.profile.scholar }})<br>
Contact: <{{ cv.profile.email }}>

***
## Education
{% for e in cv.education %}
- <span style="color:gray">{{ e.dates }}</span> **{{ e.degree }} in {{ e.field }}**, <span style="color:gray">{% if e.note %}{{ e.note }}, {% endif %}{{ e.institution }}</span>{% endfor %}

***

## Positions
{% for p in cv.positions %}
- <span style="color:gray">{{ p.years }}</span> **{{ p.title }}** <br>
<span style="color:gray">{{ p.place }}</span>{% if p.detail %}<br>
<span style="color:gray">{{ p.detail }}</span>{% endif %}
{% endfor %}

***

## Publications
[(see in details)]({{ site.baseurl }}/Publications/)

{% include cv/publications.html %}

***

## Presentations
[(see in details)]({{ site.baseurl }}/Presentations/)

{% include cv/presentations.html %}

***

## Honors
{% for h in cv.honors %}
- <span style="color:gray">{{ h.years }}</span> {{ h.name }}{% if h.from or h.amount %}, <span style="color:gray">{{ h.from }}{% if h.amount %} ({{ h.amount }}){% endif %}</span>{% endif %}{% endfor %}
