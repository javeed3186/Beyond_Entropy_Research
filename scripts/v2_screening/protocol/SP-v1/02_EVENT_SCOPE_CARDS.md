# SP-v1 — Event Scope Cards (DRAFT for researcher review)

**Status: DRAFT, NOT VALIDATED, NOT FROZEN.**
- **Source of facts:** every factual element (event name, anchor date, category, defining terms, anchor note) is
  taken **only** from `event_list.csv`, the unchanged event register. No external source was consulted and nothing
  here is externally verified.
- **What the researcher should check before approval:** items marked **[VERIFY]**. They are generic event-type
  developments that are plausible for the event but have not been checked against public records.
- **Content rules (D-F):**
  - no outlet names, outlet reputations or headlines from the collected dataset;
  - no credibility judgements;
  - no tone, sensationalism or presentation cues.

**Window rule (all cards):** from the anchor date (00:00 UTC) through anchor + 6 days inclusive, i.e. `window_start ≤
pubdate_best < window_start + 7 days` (QC protocol DT-2). The window is applied by the system from the hidden
publication date; the screener does not judge dates.

**Common exclusions (all cards):**
- items whose central subject is the outcome before it occurred → `REL_PRE_EVENT`;
- separate-story roundups → `REL_MULTI_STORY`;
- incidental mentions → `REL_PASSING_MENTION`;
- other subjects, or no explicit connection → `REL_OFF_EVENT`.

---

## E001 — US federal government shutdown ends
- **Category / anchor date:** Politics / 2025-11-12. **Window:** 2025-11-12 to 2025-11-18.
- **Event definition (register):** the end of the US federal government shutdown. The anchor is the
  resolution/reopening vote, "rather than the full shutdown period".
- **Defining terms (REL-2 aid only):** government shutdown, Congress, funding bill, back pay.
- **Included:**
  - the vote, passage or enactment that ends the shutdown;
  - the reopening itself;
  - consequences explicitly tied to the end of the shutdown: agencies or services resuming, back pay for federal
    workers, the effects of reopening on travel or benefits [VERIFY: development types];
  - reactions to the deal or vote.
- **Excluded:**
  - coverage of the shutdown period whose subject is not its end (hardship stories during the shutdown, earlier
    negotiation rounds) → `REL_OFF_EVENT`;
  - previews of whether the vote will pass → `REL_PRE_EVENT`.
- **Ambiguous (decide by REL-1; note it):**
  - a piece on the next funding deadline that mentions the reopening;
  - a profile of affected workers mentioning that pay will resume.

## E002 — Red Fort car blast in Old Delhi
- **Category / anchor date:** Politics / 2025-11-10. **Window:** 2025-11-10 to 2025-11-16.
- **Event definition (register):** the car blast near the Red Fort in Old Delhi; a single-day breaking event.
- **Defining terms:** Red Fort, Delhi car blast, explosion, India.
- **Included:**
  - the blast itself, casualties and damage;
  - the investigation, arrests and charges linked to it;
  - official and international responses to it;
  - security measures taken because of it [VERIFY: development types].
- **Excluded:**
  - unrelated security incidents;
  - general security-policy pieces that do not connect themselves to the blast → `REL_OFF_EVENT`.
- **Ambiguous:**
  - a broader terrorism or security analysis that cites the blast as one example;
  - a travel advisory listing several locations.

## E003 — WHO declares Ebola (Bundibugyo virus) PHEIC in DRC/Uganda
- **Category / anchor date:** Health / 2026-05-16. **Window:** 2026-05-16 to 2026-05-22.
- **Event definition (register):** the WHO declaration of a Public Health Emergency of International Concern for
  the Bundibugyo-virus Ebola outbreak in DRC/Uganda. The anchor is the declaration, "rather than the full ongoing
  epidemic".
- **Defining terms:** Ebola, Bundibugyo virus, DRC, Uganda, WHO, PHEIC.
- **Included:**
  - the declaration;
  - measures or responses the text attributes to the declaration: travel or border measures, funding, deployment,
    national emergency steps [VERIFY: development types];
  - reactions to the declaration.
- **Excluded:**
  - general outbreak coverage (case counts, local transmission, vaccine research) whose text does not connect itself
    to the declaration → `REL_OFF_EVENT`;
  - speculation before the declaration about whether one will be made → `REL_PRE_EVENT`.
- **Ambiguous:**
  - an outbreak update that mentions the emergency status in one sentence → usually `REL_PASSING_MENTION`; decide by
    whether the declaration is substantively covered.

## E004 — WHO Global Status Report on Cancer 2026 release
- **Category / anchor date:** Health / 2026-07-08. **Window:** 2026-07-08 to 2026-07-14.
- **Event definition (register):** the release of the WHO Global Status Report on Cancer 2026. The register notes
  this event is a "proposed replacement … pending relevance and coverage validation" **[VERIFY: event status]**.
- **Defining terms:** WHO, IARC, Global Status Report on Cancer, cancer cases, 2050.
- **Included:**
  - reporting of the report's release and its findings;
  - responses explicitly tied to the report (statements by health bodies or governments about it) [VERIFY].
- **Excluded:**
  - cancer coverage that does not reference the report → `REL_OFF_EVENT`;
  - other WHO or IARC publications.
- **Ambiguous:**
  - a cancer feature that quotes one figure from the report → usually `REL_PASSING_MENTION`.

## E005 — 2025 Cebu earthquake
- **Category / anchor date:** Disaster / 2025-09-30. **Window:** 2025-09-30 to 2025-10-06.
- **Event definition (register):** the 2025 earthquake affecting Cebu, Philippines (register keywords: Bogo,
  magnitude 6.9); a single-day natural disaster with a clear location.
- **Defining terms:** Cebu earthquake, Philippines, Bogo.
- **Included:**
  - the earthquake, casualties and damage;
  - aftershocks of this earthquake;
  - rescue, relief and recovery explicitly tied to it;
  - official and international responses [VERIFY: development types].
- **Excluded:**
  - other earthquakes or disasters, unless the text explicitly connects them to this one → `REL_OFF_EVENT`;
  - generic seismic-preparedness pieces.
- **Ambiguous:**
  - a regional disaster roundup → decide between `REL_MULTI_STORY` and REL-1 by the roundup rule.

## E006 — Hurricane Genevieve reaches Category 5
- **Category / anchor date:** Disaster / 2026-07-27. **Window:** 2026-07-27 to 2026-08-02.
- **Event definition (register):** Hurricane Genevieve (Pacific) reaching Category 5. The anchor is the Category 5
  designation, "rather than the full storm lifecycle".
- **Defining terms:** Hurricane Genevieve, Pacific hurricane, Category 5.
- **Included:**
  - the designation and the intensification to it;
  - warnings, evacuations and impacts that the text attributes to the storm at or after the designation
    [VERIFY: development types].
- **Excluded:**
  - coverage of earlier stages that does not concern the Category 5 designation or its consequences →
    `REL_OFF_EVENT`;
  - forecasts that it *may* reach Category 5 → `REL_PRE_EVENT`.
- **Ambiguous:**
  - impact or surf warnings that name the storm but not its category: decide by whether the text connects them to the
    storm at or after the designation; note it.

## E007 — Nvidia physical AI keynote at CES 2026
- **Category / anchor date:** Technology / 2026-01-06. **Window:** 2026-01-06 to 2026-01-12.
- **Event definition (register):** Nvidia's flagship CES 2026 keynote on physical AI, "narrowed to one flagship CES
  keynote rather than the full multi-day conference".
- **Defining terms:** CES 2026, Nvidia, Jensen Huang, physical AI, robotics.
- **Included:**
  - the keynote and what was announced in it;
  - reactions, analysis and market responses explicitly tied to the keynote [VERIFY].
- **Excluded:**
  - other companies' or other Nvidia announcements at CES not presented in this keynote;
  - general CES coverage → `REL_OFF_EVENT` or `REL_MULTI_STORY`;
  - previews of what the keynote will contain → `REL_PRE_EVENT`.
- **Ambiguous:**
  - a "best of CES" piece with one section on the keynote → roundup rule.

## E008 — Google I/O 2026: Gemini 3.5 and Gemini Omni launch
- **Category / anchor date:** Technology / 2026-05-19. **Window:** 2026-05-19 to 2026-05-25.
- **Event definition (register):** the Google I/O 2026 keynote launch of Gemini 3.5 and Gemini Omni. The anchor is
  the keynote launch day, "rather than the full conference".
- **Defining terms:** Google I/O 2026, Gemini 3.5 Flash, Gemini Omni.
- **Included:**
  - the launch announcements;
  - reviews, hands-on reports, reactions and competitive responses explicitly about the launched models [VERIFY].
- **Excluded:**
  - other I/O announcements not part of the Gemini 3.5 / Gemini Omni launch;
  - general AI-industry coverage → `REL_OFF_EVENT`;
  - pre-keynote predictions → `REL_PRE_EVENT`.
- **Ambiguous:**
  - an I/O recap covering many announcements → roundup rule.

## E009 — One Battle After Another wins Best Picture at the 2026 Academy Awards
- **Category / anchor date:** Entertainment / 2026-03-15. **Window:** 2026-03-15 to 2026-03-21.
- **Event definition (register):** the Best Picture win of *One Battle After Another* at the 2026 Academy Awards.
  The anchor is the Best Picture announcement, "rather than the full ceremony".
- **Defining terms:** Academy Awards 2026, Oscars, One Battle After Another, Best Picture.
- **Included:**
  - the Best Picture announcement;
  - reactions to the win;
  - consequences explicitly tied to it (box-office or streaming effects attributed to the win, statements by the
    filmmakers about it) [VERIFY].
- **Excluded:**
  - other categories or ceremony moments as the main subject;
  - red-carpet or fashion coverage;
  - predictions of the winner → `REL_PRE_EVENT`.
- **Ambiguous:**
  - a full winners list or ceremony recap → roundup rule; decide whether the Best Picture result is the
    substantively developed subject.

## E010 — Sarah Mullally installed as Archbishop of Canterbury
- **Category / anchor date:** Other / 2026-03-25. **Window:** 2026-03-25 to 2026-03-31.
- **Event definition (register):** the installation of Sarah Mullally as Archbishop of Canterbury; a single-day
  institutional event.
- **Defining terms:** Sarah Mullally, Archbishop of Canterbury, installation.
- **Included:**
  - the installation;
  - reactions to it;
  - developments the text explicitly ties to the installation (first acts or statements as Archbishop)
    [VERIFY: development types].
- **Excluded:**
  - coverage of the earlier appointment or selection process that does not concern the installation →
    `REL_OFF_EVENT`;
  - previews of the ceremony → `REL_PRE_EVENT`.
- **Ambiguous:**
  - a profile published in the window that mentions the installation briefly → decide between
    `REL_PASSING_MENTION` and REL-1.
