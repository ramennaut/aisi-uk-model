# Codebook

Many columns with fixed categories use `not_found` or `not_applicable` when a value was not found or does not apply. In other columns, an empty cell means the same.

## `data/units.csv`

Each row is one unit. Kenya also has a row, with `in_scope` set to `false`, because it holds a Network seat but has no unit.

| Column | Type or values |
| --- | --- |
| `unit_id` | ID |
| `jurisdiction` | name as written in the source or as officially used |
| `unit_name` | name as written in the source or as officially used |
| `in_scope` | `true` or `false` |
| `network_member` | `true` or `false` |
| `five_eyes` | `true` or `false` |
| `announced_date` | `YYYY-MM-DD` |
| `announced_by` | `head_of_government`, `collective_executive`, `minister_or_agency`, `not_applicable` |
| `instrument_date` | `YYYY-MM-DD` |
| `resources_activity_date` | `YYYY-MM-DD` |
| `established_date` | `YYYY-MM-DD` |
| `established_route` | `instrument`, `resources_and_activity`, `not_established` |
| `active_date` | `YYYY-MM-DD` |
| `legal_basis_type` | `statute`, `executive_instrument`, `policy_document`, `announcement_only`, `not_applicable` |
| `statutory_powers_over_developers` | `true` or `false` |
| `parent_powers_over_developers` | `yes`, `not_found`, `not_checked`, `not_applicable` |
| `parent_powers_holder` | name as written in the source or as officially used |
| `build_type` | `new_dedicated_unit`, `designated_existing_body`, `coordinator_of_existing_bodies`, `network_seat_only` |
| `araujo_2024_class` | `first_wave`, `contemporaneous_distinct`, `potentially_similar_to_first_wave`, `potentially_new_trend`, `not_classified` |
| `budget_status` | `reported`, `not_found`, `none_dedicated`, `not_applicable` |
| `staff_status` | `reported`, `not_found`, `none_dedicated`, `not_applicable` |

Each row has a unique `unit_id`.

## `data/unit_figures.csv`

Each row is one budget or staff figure for a unit.

| Column | Type or values |
| --- | --- |
| `figure_id` | ID |
| `unit_id` | ID |
| `figure_type` | `budget`, `staff` |
| `value` | number, the amount for budget and the count for staff |
| `currency` | `GBP`, `USD`, `EUR`, `JPY`, `SGD`, `CAD`, `AUD`, `KRW` |
| `count_type` | `exact`, `approximate`, `minimum` |
| `budget_kind` | `allocation`, `existing_base`, `budget_request`, `supplementary_budget`, `grant`, `announced_commitment` |
| `budget_scope` | `unit`, `host_body`, `predecessor_body` |
| `staff_scope` | `all_staff`, `all_staff_including_concurrent`, `technical_staff`, `safety_sub_unit`, `dedicated_posts` |
| `period_start` | `YYYY` |
| `period_end` | `YYYY` |
| `date` | `YYYY-MM-DD` |
| `date_precision` | `day`, `month`, `year`, `none` |
| `source_type` | `government`, `developer`, `secondary` |
| `passage_id` | ID |
| `source_url` | URL |
| `evidence_quote` | exact text |
| `quote_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `quote_translation_en` | exact text |
| `quote_translation_source` | `not_applicable`, `official`, `machine`, `claude`, `professional` |
| `quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |

Each row has a unique `figure_id`.

## `data/mandates.csv`

Each row is one verbatim passage from a mandate document. A document from which no passage was extracted has one row, with the passage columns empty. Columns starting with `doc_` describe the document and repeat on each of its rows. The true or false columns mark the units and codes of the document and of the passage.

| Column | Type or values |
| --- | --- |
| `doc_id` | ID |
| `doc_title` | exact text |
| `doc_date` | `YYYY-MM-DD` |
| `doc_date_precision` | `day`, `month`, `year`, `none` |
| `doc_type` | `statute`, `executive_order`, `decision`, `policy_paper`, `budget_document`, `press_release`, `speech`, `briefing_note`, `public_notice`, `report`, `web_page`, `news_article` |
| `doc_legislative_status` | `hard_law`, `soft_law`, `other` |
| `doc_mandate_role` | `founding`, `amendment`, `description` |
| `doc_url` | URL |
| `doc_source_type` | `government`, `developer`, `secondary` |
| `doc_original_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `doc_translation` | `original`, `official_translation`, `unofficial_translation`, `machine_translation`, `unknown` |
| `doc_translation_source` | name as written in the source or as officially used |
| `doc_status` | `used`, `excluded`, `not_retrieved` |
| `passage_id` | ID |
| `location` | name as written in the source or as officially used |
| `passage_text` | exact text |
| `passage_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `passage_translation_en` | exact text |
| `passage_translation_source` | `not_applicable`, `official`, `machine`, `claude`, `professional` |
| `passage_quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |
| `statement_type` | `mandate`, `capability`, `resources`, `founding_event`, `completed_activity`, `unclear` |
| `counted` | `true` or `false` |
| `exclusion_reason` | `resources`, `completed_activity`, `unit_not_named`, `other_body`, `proposed_unit`, `no_unit` |
| `access_search_match` | exact text |
| `access_reading` | `model_access`, `testing_before_release`, `model_access_and_testing_before_release`, `release_timing_unclear`, `none`, `not_matched` |
| `testing_stage` | `pre_release`, `post_release`, `pre_and_post_release`, `not_specified`, `methods_only`, `not_applicable` |
| `doc_unit_<value>` | `true` or `false`, one column for each of `GBR`, `USA`, `EU`, `JPN`, `SGP`, `CAN`, `KOR`, `FRA`, `AUS`, `DEU`, `KEN` |
| `doc_citation_<value>` | `true` or `false`, one column for each of `UK_UNIT`, `US_UNIT`, `BLETCHLEY`, `SEOUL`, `PARIS`, `NETWORK` |
| `unit_<value>` | `true` or `false`, one column for each of `GBR`, `USA`, `EU`, `JPN`, `SGP`, `CAN`, `KOR`, `FRA`, `AUS`, `DEU`, `KEN` |
| `function_<value>` | `true` or `false`, one column for each of `ECO`, `ENF`, `EVAL`, `GOV`, `INT`, `MON`, `RES`, `STD` |
| `framing_<value>` | `true` or `false`, one column for each of `COMP`, `FRNT`, `HARM`, `INCL`, `RIVL`, `SECU`, `TRST` |
| `risk_<value>` | `true` or `false`, one column for each of `1_1`, `1_2`, `1_3`, `2_1`, `2_2`, `3_1`, `3_2`, `4_1`, `4_2`, `4_3`, `5_1`, `5_2`, `6_1`, `6_2`, `6_3`, `6_4`, `6_5`, `6_6`, `7_1`, `7_2`, `7_3`, `7_4`, `7_5`, `7_6`, `4_3_cyber`, `4_3_weapons` |
| `target_<value>` | `true` or `false`, one column for each of `developer_general_purpose`, `developer_specialized`, `deployer`, `governance_actor`, `user`, `infrastructure_provider`, `affected_stakeholder` |
| `citation_<value>` | `true` or `false`, one column for each of `UK_UNIT`, `US_UNIT`, `BLETCHLEY`, `SEOUL`, `PARIS`, `NETWORK` |

## `data/activities.csv`

Each row is one activity record. Quotes not in English have an English translation. The true or false columns mark the record's codes, partner units, exclusion reasons, and source languages.

| Column | Type or values |
| --- | --- |
| `activity_id` | ID |
| `unit_id` | ID |
| `date` | `YYYY-MM-DD` |
| `date_precision` | `day`, `day_or_month`, `on_or_before` |
| `activity_type` | `evaluation_report`, `joint_testing`, `agreement`, `guidance`, `research_output`, `convening`, `international_role`, `government_support`, `grant_or_program`, `enforcement_action`, `other` |
| `evidence_quote` | exact text |
| `quote_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `quote_translation_en` | exact text |
| `quote_translation_source` | `not_applicable`, `official`, `machine`, `claude`, `professional` |
| `source_url` | URL |
| `source_title` | exact text |
| `source_type` | `government`, `developer`, `secondary` |
| `attribution` | `own`, `joint`, `parent_or_member` |
| `evidence_strength` | `strong`, `moderate`, `weak` |
| `access_level` | `none`, `methods_only`, `released_model`, `unreleased_model`, `unclear` |
| `release_timing_evidence` | `stated_pre_release`, `early_version`, `public_model`, `not_stated`, `not_applicable` |
| `agreement_form` | `bilateral`, `multilateral`, `not_applicable` |
| `legislative_status` | `soft_law`, `other`, `not_applicable` |
| `counted` | `true` or `false` |
| `function_<value>` | `true` or `false`, one column for each of `ECO`, `ENF`, `EVAL`, `GOV`, `INT`, `MON`, `RES`, `STD` |
| `framing_<value>` | `true` or `false`, one column for each of `COMP`, `FRNT`, `HARM`, `INCL`, `RIVL`, `SECU`, `TRST` |
| `risk_<value>` | `true` or `false`, one column for each of `1_1`, `1_2`, `1_3`, `2_1`, `2_2`, `3_1`, `3_2`, `4_1`, `4_2`, `4_3`, `5_1`, `5_2`, `6_1`, `6_2`, `6_3`, `6_4`, `6_5`, `6_6`, `7_1`, `7_2`, `7_3`, `7_4`, `7_5`, `7_6`, `4_3_cyber`, `4_3_weapons` |
| `target_<value>` | `true` or `false`, one column for each of `developer_general_purpose`, `developer_specialized`, `deployer`, `governance_actor`, `user`, `infrastructure_provider`, `affected_stakeholder` |
| `partner_<value>` | `true` or `false`, one column for each of `GBR`, `USA`, `EU`, `JPN`, `SGP`, `CAN`, `KOR`, `FRA`, `AUS`, `DEU`, `KEN` |
| `excluded_<value>` | `true` or `false`, one column for each of `parent_or_member_body`, `no_unit`, `weak_evidence` |
| `source_language_<value>` | `true` or `false`, one column for each of `en`, `ja`, `ko`, `fr`, `de` |
| `quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |

Each row has a unique `activity_id`.

## `data/lists.csv`

Each row is one value from an open-ended list, such as the developers in an activity or the models it tested. To get one list, filter by `record_type` and `list_type`.

| Column | Type or values |
| --- | --- |
| `record_type` | `unit`, `document`, `activity`, `network_role` |
| `record_id` | ID |
| `list_type` | `parent_body`, `issuer`, `actor_named`, `publisher`, `additional_source_url`, `other_partner`, `developer`, `model_tested` |
| `value` | value of the type named in `list_type` |

Each row has a unique combination of `record_type`, `record_id`, `list_type`, and `value`.

## `data/network_roles.csv`

Each row is one unit's part in one Network initiative. The initiative's details repeat on each of its rows.

| Column | Type or values |
| --- | --- |
| `role_id` | ID |
| `initiative_id` | ID |
| `initiative` | name as written in the source or as officially used |
| `initiative_group` | `joint_testing`, `research_and_guidance`, `meeting` |
| `initiative_date` | `YYYY-MM-DD` |
| `initiative_date_precision` | `day`, `month` |
| `unit_id` | ID |
| `role` | `led`, `took_part` |
| `evidence_quote` | exact text |
| `source_url` | URL |
| `source_type` | `government`, `developer`, `secondary` |
| `source_record` | ID |
| `quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |

Each row has a unique `role_id`.

## `data/milestones.csv`

Each row is one dated founding milestone or rename of a unit or of the Network, whose `entity_id` is `NETWORK`. Each row has a source and an exact quote. A unit has at most one `announced` row and one `active` row, one or more `instrument` rows if it has a founding act, and any number of `renamed` and `moved` rows.

| Column | Type or values |
| --- | --- |
| `milestone_id` | ID |
| `entity_id` | ID |
| `milestone_type` | `announced`, `instrument`, `active`, `renamed`, `moved` |
| `date` | `YYYY-MM-DD` |
| `date_precision` | `day`, `month`, `year`, `on_or_before` |
| `basis` | `speech`, `press_release`, `policy_paper`, `predecessor_converted`, `ministerial_announcement`, `leadership_appointed`, `website_name_change`, `decision_adopted`, `entry_into_force`, `ministerial_meeting`, `launch_event`, `ministerial_launch`, `designation`, `statute_promulgated`, `national_security_council_decision`, `ministerial_setup`, `start_of_operations`, `statement_signed`, `mission_statement_adopted`, `first_meeting`, `network_meeting` |
| `instrument_title` | exact text |
| `before` | name as written in the source or as officially used |
| `after` | name as written in the source or as officially used |
| `doc_id` | ID |
| `passage_id` | ID |
| `source_url` | URL |
| `evidence_quote` | exact text |
| `quote_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `quote_translation_en` | exact text |
| `quote_translation_source` | `not_applicable`, `official`, `machine`, `claude`, `professional` |
| `source_type` | `government`, `developer`, `secondary` |
| `quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |

Each row has a unique `milestone_id`.

## `data/events.csv`

Each row is one AI summit or Network meeting, with a source and an exact quote. The dataset uses these events to time the units' founding. An event dated only to a month spans the whole month.

| Column | Type or values |
| --- | --- |
| `event_id` | ID |
| `event_name` | name as written in the source or as officially used |
| `event_type` | `ai_summit`, `network_meeting` |
| `start_date` | `YYYY-MM-DD` |
| `end_date` | `YYYY-MM-DD` |
| `date_precision` | `day`, `month` |
| `initiative_id` | ID |
| `source_url` | URL |
| `source_type` | `government`, `developer`, `secondary` |
| `evidence_quote` | exact text |
| `quote_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |

Each row has a unique `event_id`.

## `data/unit_evidence.csv`

Each row gives the evidence for one unit field in `units.csv` or one parent body in `lists.csv`. Labels, dates taken from `milestones.csv`, and statuses taken from `unit_figures.csv` have no row. A row points to a record already in the dataset, gives its own source and exact quote, or states that no evidence was found or that the field was not checked.

| Column | Type or values |
| --- | --- |
| `unit_id` | ID |
| `field` | `announced_by`, `network_member`, `five_eyes`, `legal_basis_type`, `statutory_powers_over_developers`, `parent_powers_over_developers`, `build_type`, `araujo_2024_class`, `parent_body` |
| `value` | value of the field named in field |
| `evidence_basis` | `dataset_record`, `source`, `not_found`, `not_checked`, `not_applicable` |
| `record_table` | `milestones`, `passages`, `documents`, `activities` |
| `record_id` | ID |
| `source_url` | URL |
| `location` | exact text |
| `evidence_quote` | exact text |
| `quote_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `quote_translation_en` | exact text |
| `quote_translation_source` | `not_applicable`, `official`, `machine`, `claude`, `professional` |
| `source_type` | `government`, `developer`, `secondary` |
| `quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |

Each row has a unique combination of `unit_id`, `field`, and `value`.

## `data/activity_attachments.csv`

Each row is one document that an activity's source page attaches or links to, such as the report a news post attaches. Each row has an exact quote checked against the document itself. `relation` says whether the page attaches the file or links to it. The activity's codes are in `activities.csv`. `attachment_url` is empty for the 9 files attached to the Korean institute's pages, which are downloaded from the activity's source page under `attachment_file_name`. `attachment_file_name` is empty for linked documents and where the file name was not recorded. `document_date` is empty where the document gives no date.

| Column | Type or values |
| --- | --- |
| `attachment_id` | ID |
| `activity_id` | ID |
| `attachment_title` | exact text |
| `document_type` | `report`, `paper`, `press_release`, `blog_post`, `table` |
| `issuer` | name as written in the source or as officially used |
| `document_date` | `YYYY-MM-DD` |
| `date_precision` | `day`, `month`, `year` |
| `relation` | `attached`, `linked` |
| `attachment_file_name` | exact text |
| `attachment_url` | URL |
| `source_type` | `government`, `developer`, `secondary` |
| `evidence_quote` | exact text |
| `quote_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `quote_translation_en` | exact text |
| `quote_translation_source` | `not_applicable`, `official`, `machine`, `claude`, `professional` |
| `quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |

Each row has a unique `attachment_id`.

## `data/reporting_influence.csv`

Each row is one statement by a developer that it changed a model, its safeguards, or a product because of a unit's findings. Each row links to the activity record whose source contains the statement. The table covers only the sections on the institutes' testing in seven developer documents, so it is a lower bound (README, *How records were collected and coded*).

| Column | Type or values |
| --- | --- |
| `influence_id` | ID |
| `unit_id` | ID |
| `record_table` | `activities` |
| `record_id` | ID |
| `developer` | name as written in the source or as officially used |
| `link` | `stated`, `implied` |
| `source_url` | URL |
| `location` | exact text |
| `evidence_quote` | exact text |
| `quote_language` | `en` |
| `source_type` | `developer` |
| `quote_check` | `full_source` |

Each row has a unique `influence_id`.

- `link` is `stated` where the source says the change responded to the unit's findings, and `implied` where the source reports a change only after describing the findings.
- `unit_id` is the unit whose findings the statement concerns. A statement about both the UK AISI and CAISSI has one row for each, with the same quote.

## `data/codes.csv`

Each row is one function, framing, citation, risk, or target code with its definition. Framing and citation codes also carry the text pattern that applies them.

| Column | Type or values |
| --- | --- |
| `dimension` | `function`, `framing`, `citation`, `risk`, `target` |
| `code` | ID |
| `label` | short name of the code |
| `definition` | exact text |
| `pattern` | regular expression, applied case-insensitively |

Each row has a unique `code`.

## `supplementary/framing_exclusions.csv`

Each row is a phrase removed before the framing patterns are matched, or a single match that was removed manually.

| Column | Type or values |
| --- | --- |
| `exclusion_type` | `phrase_removed`, `match_removed` |
| `pattern` | regular expression, applied case-insensitively |
| `record_id` | ID |
| `code` | ID |
| `reason` | exact text |

## `supplementary/search_strings.csv`

Each row is one search string. The strings were written after collection by working back from the sources, because the terms used during collection were not logged.

| Column | Type or values |
| --- | --- |
| `string_id` | ID |
| `scope` | `GBR`, `USA`, `EU`, `JPN`, `SGP`, `CAN`, `KOR`, `FRA`, `AUS`, `DEU`, `KEN`, `NETWORK`, `CANDIDATE`, `FIELD` |
| `block` | `names`, `official_sites`, `developers_and_agreements`, `unit_fields` |
| `search_string` | exact text, in Google search syntax |
| `sources_matched` | number |

Each row has a unique `string_id`.

- `block` groups the strings. `names` holds the unit's names in English and in its local language, including former names and, for Singapore, the authority the institute works with. `official_sites` requires an AI term in the local language and limits results to the government's sites. `developers_and_agreements` requires a developer name or an agreement term, a place name, and a topic term. `unit_fields` is the search for the Five Eyes field in `units.csv`.
- `sources_matched` is the number of rows for the string in `search_matches.csv`, that is, the number of dataset sources of any scope that the string matches.

## `supplementary/search_matches.csv`

Each row is one dataset source and one search string that matches it. Every source that a record cites has at least one row. The four candidate documents listed as not retrieved have no rows, because no quote comes from them.

| Column | Type or values |
| --- | --- |
| `source_key` | URL, or the `attachment_id` of a file attached to a page |
| `string_id` | ID |
| `match_basis` | `title_or_quote`, `full_page` |

Each row has a unique combination of `source_key` and `string_id`.

- `match_basis` is `title_or_quote` where the source's title or a quote taken from it contains a term from each bracket of the string and, for an `official_sites` string, the source's address is on a listed site. Dates are not tested, because some sources give none. `full_page` means the title and quotes lack the terms but the full page contains them. The full-page match was checked for three sources on November 18, 2026.

## `supplementary/search_check.csv`

Each row is one result of twelve queries built from the search strings and run with Claude's web search tool on November 18, 2026. The tool returns about ten results per query and accepts quoted phrases and a list of allowed sites, so the queries are shortened versions of the strings.

| Column | Type or values |
| --- | --- |
| `query_id` | ID |
| `scope` | `GBR`, `USA`, `EU`, `JPN`, `SGP`, `CAN`, `KOR`, `FRA`, `AUS`, `DEU`, `NETWORK`, `DEV` |
| `query` | exact text |
| `site_limit` | exact text |
| `run_date` | `YYYY-MM-DD` |
| `rank` | number |
| `result_url` | URL |
| `result_class` | `in_dataset`, `in_dataset_other_address`, `added_after_check`, `not_an_activity`, `outside_window` |
| `dataset_record` | ID |

Each row has a unique combination of `query_id` and `rank`.

- `result_class` takes five values. `in_dataset` means the dataset cited the address at the time of the run. `in_dataset_other_address` means the dataset holds the same document or event under another address, given in `dataset_record`. `added_after_check` means the page records an output of a unit within the window that the dataset did not hold, and `dataset_record` gives the record added for it. `not_an_activity` means the page does not record a dated output or event of a unit, such as a home page, an index, an FAQ, a job advertisement, or secondary commentary. `outside_window` means the page dates from after October 31, 2026.

## Milestone types in `milestones.csv`

- `announced` is the first public statement that the government will create the unit.
- `instrument` is a founding act. A government body, such as a legislature, head of government, ministry, department, agency, or the European Commission, sets up or designates the unit by a law, an executive order, a decision, or a ministerial or departmental order. The body's own release counts if it states that the unit has been set up or designated. A release saying that a unit will be set up is an `announced` row. `instrument_title` names the document. A unit can have several `instrument` rows, such as Korea's ministerial launch and its later statute, and `instrument_date` is the earliest.
- `active` is the first documented sign that the unit works, such as a launch event, the start of operations, entry into force, or the appointment of its leadership. `basis` says which.
- `renamed` is a change of name, with the old name in `before` and the new name in `after`.
- `moved` is a move to a new parent body, with the new parent in `after` and, where the source names it, the old parent in `before`. A change to a unit's tasks is not a milestone. It is a document in `mandates.csv` with `doc_mandate_role` set to `amendment`.
- `date_precision` is `on_or_before` when the event happened by that date, such as a new name first seen on a website.

## Founding rule

- A unit is established on the earlier of two dates. The first is `instrument_date`, the date of its earliest founding act (`instrument` in `milestones.csv`). The second is `resources_activity_date`, the first date by which a budget naming the unit, its staff, and a counted activity record had all been documented (`establishment.csv`).
- A budget is a figure in `unit_figures.csv` from a budget document, an appropriation, or a government statement of funds that names the unit. Staff is a staff figure or a government source naming the unit's appointed head. Activity is the unit's earliest counted record in `activities.csv`.
- `established_route` is `instrument` when the founding act came first, `resources_and_activity` when the three criteria were met first, and `not_established` when neither date exists.
- Units in scope are those established by October 31, 2026. Countries whose institutes were only announced, planned, proposed, or signed up to by then are in `candidates.csv`.

## `data/establishment.csv`

Each row is one criterion of the founding rule (budget, staff, or activity) for a unit without a founding act. A row either points to the record that shows the criterion, with the same date, or gives its own source and exact quote.

| Column | Type or values |
| --- | --- |
| `unit_id` | ID |
| `criterion` | `budget`, `staff`, `activity` |
| `date` | `YYYY-MM-DD` |
| `record_table` | `unit_figures`, `milestones`, `activities`, or empty when the row gives its own source |
| `record_id` | ID |
| `source_url` | URL |
| `evidence_quote` | exact text |
| `quote_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `source_type` | `government`, `developer`, `secondary` |
| `quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |

Each row has a unique combination of `unit_id` and `criterion`.

## `data/candidates.csv`

Each row is one source on a country whose AI safety institute was announced, planned, proposed, or only signed up to, but not established by October 31, 2026. A country can have several rows.

| Column | Type or values |
| --- | --- |
| `candidate_record_id` | ID |
| `country_code` | ID |
| `country` | name as written in the source or as officially used |
| `candidate_name` | name as written in the source or as officially used |
| `network_member` | `true` or `false` |
| `status` | `announced`, `planned`, `proposed`, `signed_only` |
| `status_date` | `YYYY-MM-DD` |
| `source_url` | URL |
| `evidence_quote` | exact text |
| `quote_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `quote_translation_en` | exact text |
| `quote_translation_source` | `not_applicable`, `official`, `machine`, `claude`, `professional` |
| `source_type` | `government`, `developer`, `secondary` |
| `quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |

Each row has a unique `candidate_record_id`.

- `status` is `announced` when a government said it will set up an institute, `planned` when a policy or plan says it will, `proposed` when a budget proposal or an official's proposal has not yet been adopted, and `signed_only` when the country signed the 2024 Seoul Statement of Intent but has not announced an institute.
- None of these statuses is a founding act, and no row shows a budget naming the institute together with staff and activity, so these countries fall outside the sample.
- Norway's row quotes version 1.0.10 of Accelerate Europe's AI Security Institutes tracker, checked against its data file, because the Norwegian government's pages refuse the checking tool. Spain's row quotes the IA360 plan itself. The rows whose quote is also a passage in `candidate_passages.csv` have `quote_check` set to `matches_passage`. They are IND-C01 (IND-D01-P004) and ESP-C01 (ESP-D01-P001).

## `data/candidate_passages.csv`

Each row is one verbatim passage from an official document about a planned or announced institute of a country in `candidates.csv`. The document's details repeat on each of its rows. An official document that was found but not retrieved has one row. Passages on Kenya are in `mandates.csv` because Kenya has a row in `units.csv`, so each passage sits in exactly one of the two files.

| Column | Type or values |
| --- | --- |
| `country_code` | ID |
| `doc_id` | ID |
| `doc_title` | exact text |
| `doc_issuer` | name as written in the source or as officially used |
| `doc_date` | `YYYY-MM-DD` |
| `doc_date_precision` | `day`, `month`, `year`, `none` |
| `doc_type` | `statute`, `executive_order`, `decision`, `policy_paper`, `budget_document`, `press_release`, `speech`, `briefing_note`, `public_notice`, `report`, `web_page`, `news_article` |
| `doc_url` | URL |
| `doc_source_type` | `government`, `developer`, `secondary` |
| `doc_original_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `doc_status` | `used`, `not_retrieved` |
| `passage_id` | ID |
| `location` | name as written in the source or as officially used |
| `passage_text` | exact text |
| `passage_language` | `en`, `ja`, `ko`, `fr`, `de`, `zh`, `es`, `it`, `pt`, `nl`, `sw`, `no` |
| `passage_translation_en` | exact text |
| `passage_translation_source` | `not_applicable`, `official`, `machine`, `claude`, `professional` |
| `passage_quote_check` | `full_source`, `matches_passage`, `matches_activity`, `site_blocked`, `not_yet_checked` |
| `passage_topic` | `establishment`, `resources`, `mandate`, `other` |

Each row has a unique combination of `doc_id` and `passage_id`.

- Only official documents are included, so `doc_source_type` is `government` on every row. Statements reported only in the news are not included, such as the Malaysian Ministry of Digital's statement of July 28, 2026, as Bernama reported it.
- `passage_topic` takes the first value that applies. `establishment` is a statement about whether or when the institute is or will be set up. `resources` is a statement about its money, staff, or computing. `mandate` is a statement of its tasks or purpose. `other` is anything else, such as the body it sits in.
- The passages are not coded for functions, framings, risks, or targets, and no analysis counts them, because the institutes are outside the sample.
- `not_retrieved` marks an official document that the checking tool could not open, so no passage was taken from it. The documents marked `not_retrieved` are India's AI Governance Guidelines (IND-D03), whose recommendation on the institute IND-D02 reproduces, and Norway's budget press releases and budget proposal for 2027 (NOR-D01 to NOR-D03). Their titles and dates come from search results.
- Every passage was checked against its full source in November 2026. The checking tool either confirmed that the document holds the passage character for character or returned the text in consecutive pieces. ESP-D01's translations are by Claude.
- MYS-D02 and MYS-D03 are undated pages of AI Malaysia Berhad, the national AI agency under the Ministry of Digital. MYS-D02 lists the Malaysia AI Safety Institute as one of the agency's six functions. AI Malaysia Bhd still named the institute's establishment as a priority on September 12, 2026 (MYS-C01), so Malaysia's status stays `announced`.
- No official document on Italy's or Indonesia's institute was found.

## Testing stage and release timing

- `testing_stage` in `mandates.csv` applies to passages coded for evaluation. `pre_release` means the passage refers to testing before deployment or release, `post_release` to systems already deployed, in use, or adopted, and `pre_and_post_release` to both. `not_specified` means evaluation without saying when, and `methods_only` means evaluation methods, criteria, or benchmarks without testing models. Passages not coded for evaluation are `not_applicable`. Claude coded `testing_stage` from the passage text, and a second coder has not yet checked it.
- `release_timing_evidence` in `activities.csv` records what the sources say about when a model was tested. It is `stated_pre_release` when `access_level` is `unreleased_model`, `public_model` when it is `released_model`, and `not_applicable` when it is `none` or `methods_only`. When `access_level` is `unclear`, it is `early_version` if a source mentions an early snapshot, checkpoint, version, or early access, and `not_stated` otherwise.

## `doc_mandate_role` in `mandates.csv`

- `founding` is a document that creates or designates the unit or sets its first tasks. This includes a proposal for a unit that does not exist yet, such as Kenya's draft policy.
- `amendment` is a document that adds, removes, or refocuses an existing unit's tasks, such as the UK's February 2025 press release or the AI Act.
- `description` is a document that describes the unit's tasks without changing them, such as a briefing note, speech, budget request, or web page.
- Claude coded `doc_mandate_role` from each document, and a second coder has not yet checked it.

## Notes on records added after the tracker check

- USA-A023 and USA-A045 both come from Anthropic's Claude Opus 4.5 system card. USA-A023 quotes the biological red-teaming section, which does not say when the testing took place, so it stays `unclear`. USA-A045 quotes section 7.5, which calls the testing pre-deployment.
- GBR-A080 is `unclear` because Google DeepMind's report says the institute was given versions of Gemini 4 Argon with and without full safety mitigations but not whether this came before release. The UK minister's speech of October 12, 2026, an additional source, does not say either.
- JPN-A028 quotes the heading in Japan's National Status Report 2025 that lists the Chief AI Officer guides among the institute's key actions, since the guides themselves name the institute only on their covers.
- USA-A046, the US institute's strategic vision, is coded `other` because it sets out the institute's own plans and not guidance for others.
- GBR-A090 to GBR-A113, USA-A047, and JPN-A032 to JPN-A036 come from reading the title of every tracker output the records did not yet cite. Each is dated by the date on the unit's own page, which can differ by a few days from the tracker's date.
- GBR-A094, the UK institute's research agenda, is coded `other` because it sets out the institute's own priorities and not guidance for others.
- GBR-A103 is the International AI Safety Report 2026, coded `joint` because the report lists UK institute staff among its contributors, while independent experts led by its chair wrote it. Its publisher is recorded as the Department for Science, Innovation and Technology, whose report number (DSIT 2026/001) it carries.
- GBR-A103's `source_type` is `government`, since the report is published by the UK government on behalf of the countries that back it, although the copy cited is on arXiv. AUS-A009's `source_type` is `secondary`, since its source is the Gradient Institute's page announcing the report the Australian institute commissioned from it.
- The Australian institute's report on epistemic safety in scalable oversight records the same research as AUS-A013, so its two pages are additional sources of AUS-A013 rather than a new record.
- AUS-A015 is coded `unclear`. The general manager says the institute did early testing of "a model like Astra that just got released" but does not say whether the testing came before release.
- KOR-A036 is coded `joint`. The institute's page says it took part in writing the Frontier AI Risk Update for the first half of 2026 with AI Risk Explorer and prepared the Korean edition. The report (KOR-A036-D1) names AI Risk Explorer staff as its original authors and institute staff as reviewers and editors of the Korean edition. The page and report were checked against copies the researcher supplied, because the site refuses the checking tool.
- USA-B03 and USA-B04 are ceilings ("up to") in the explanatory statements for fiscal years 2026 and 2024. AUS-B02 (AUD 3.5 million in 2025/26, from a news report) and the budget update's AUD 3.6 million for the same year differ, and both are kept with their sources.

## Documents without passages

- JP-03 is `excluded` because it is the Japanese original of JP-01, which quotes the Ministry of Economy, Trade and Industry's official English version of the same release.
- SG-05 is `excluded` because its page has no text beyond the title and date. It links to the 2026 Singapore Consensus, which sets research priorities rather than the unit's tasks.
- KE-01 is a call for comments on Kenya's draft policy (KE-03). It describes the consultation and states no tasks for a unit.
- US-01, US-04, and KE-03 have passages, but none is counted, and each passage's `exclusion_reason` says why.

## Source types

Every file that cites a source uses the same three source types, in `doc_source_type` in `mandates.csv` and in `source_type` elsewhere. `government` and `developer` are primary sources.

- `government` is a government, parliament, or intergovernmental body, or a body hosting a unit, such as a ministry, agency, institute, the European Commission, or Nanyang Technological University for Singapore's institute.
- `developer` is an AI company's own publication, such as a system card or company announcement. It is kept apart from `government` because a developer reporting its own testing is a primary but interested source.
- `secondary` is anything else, such as news outlets, law firm notes, research papers, and reference works like Wikipedia.

## Checks of quotes against full sources

- `quote_check` in `milestones`, `events`, `unit_figures`, `unit_evidence`, `network_roles`, `activities`, and `activity_attachments`, and `passage_quote_check` in `mandates.csv`, say whether the quote was found in its full source.
- The check was run in November 2026. Each source page or document was opened and the quote confirmed word for word, ignoring differences in quote marks, apostrophes, dashes, spacing, and abbreviation tooltips. Where the checking tool could not open a source, the check used a copy from the official site that the researcher downloaded (DE-02, SG-01, KR-02, US-05, EU-01, KE-03, and two Australian pages) or pasted (US-02, SG-02, KR-03, and KR-04). Where the cited page could not be opened but another official copy of the same text could, e.g., a www variant, another copy of a system card PDF, or the same statement on another government site, `source_url` points to the copy that was checked.
- Every quote in the dataset was found in its full source, i.e., all 347 activity quotes and all 484 mandate passages, including those not counted, and every quote in the other tables. GBR-S02 and GBR-S03 were checked against the UK written answer 33991 as the researcher copied it from the Parliament site, and AUS-S01 and AUS-A015 against the proof Hansard of the September 18, 2026, hearing (pages 26 and 25) that the researcher downloaded, since both sites refuse the checking tool. Some quotes were corrected during the check, e.g., where collection had added spaces or cut a sentence short, and the changes are listed in `README.md`. `site_blocked` and `not_yet_checked` remain in the codebook for records added later.
- The records added after the tracker check (GBR-A080 to GBR-A113, USA-A045 to USA-A047, JPN-A026 to JPN-A036, and KOR-A036) and their new budget figures were checked differently. The checking tool returns at most about 125 characters at a time, so it either confirmed that the page holds the quoted text character for character or returned the sentence in consecutive verbatim pieces.
- The quotes of SGP-A017 and KOR-A002-D1 were checked differently. SGP-A017's page would not give its full text to the checking tool, so the tool was asked whether the page holds the quoted sentence character for character, and it confirmed that it does. KOR-A002-D1's quote runs across a page break and a footnote in the report, so its two halves were checked separately.
- Each quote in `activity_attachments.csv` was checked against the attached document that the researcher downloaded. KOR-A023-D1 is a scanned report, so its quote was read from the page image. Translations of Korean attachment quotes are by Claude, except KOR-A035-D1, whose English comes from the page it is attached to, and KOR-A036-D1, which has a machine translation.
- A row of a source table is one passage, written as each column header and cell joined by " | ", such as KE-03-P009 and US-05-P004. The check confirmed every cell in the source table.
- For passages in French and German, `passage_text` holds the original sentence and `passage_translation_en` an English translation, as for activity quotes. The translations are machine translations, which Claude corrected where the check found errors (FR-01-P001, FR-01-P007, FR-02-P003, FR-02-P004, FR-02-P008, FR-02-P010, DE-02-P003, DE-02-P006). DE-02's English comes from a browser translation of the ministry's German page, and every DE-02 passage quotes the German original.

## Languages and translations

- `quote_language`, or `passage_language` in `mandates.csv`, is the language of the quoted text. A quote is always in the language of the page or document it was copied from.
- In `mandates.csv`, `doc_original_language` is the language the document was first issued in, and `doc_translation` says what the passages quote. `original` means they quote the original-language text. `official_translation` means they quote an English version published by the issuing government. `unofficial_translation` means they quote an English version by someone else, and `machine_translation` means they quote a machine translation.
- DE-01, DE-02, FR-01, and FR-02 are quoted in their original language and not in English.
- Four mandate documents are quoted from an English translation. JP-01 uses the official translation by the Ministry of Economy, Trade and Industry, JP-02 the official translation by the Cabinet Office of Japan, KR-01 the official translation by the Ministry of Science and ICT, and KR-02 an unofficial translation by the Future of Life Institute and ETRI. These passages are in English, so they have no separate translation, but the original-language text is the authoritative version.
- In `activities.csv`, the `source_language_<code>` columns mark every language that the source page is available in, and `quote_language` marks the language quoted.
- `quote_translation_source`, or `passage_translation_source` in `mandates.csv` and `candidate_passages.csv`, says who made each translation. It takes one of five values.
- `not_applicable` means the quote is in English.
- `official` means the source itself publishes the English text, e.g., KOR-A020, whose page carries the institute's own English version. For an attachment, the English may come from the page the file is attached to, e.g., KOR-A035-D1.
- `machine` means a machine translation that no one has reviewed, made by the AI research agent during collection or by a browser.
- `claude` means Claude wrote or corrected the translation after reading the original during the quote check.
- `professional` means a professional translator has reviewed it. No translation has this value yet.
- Of the non-English activity quotes, 41 are `machine`, 11 are `claude`, and 4 are `official`. Of the mandate passages, 28 are `machine` and 8 are `claude`. Milestones have 5 `machine` and 1 `claude`, unit figures have 5 `machine`, and unit evidence has 1 `machine`. Activity attachments have 1 `machine`, 3 `claude`, and 1 `official`. Candidates have 1 `claude`, and candidate passages have 6 `claude`.
- Framing codes are matched on the English translation, so a change to a translation can change them. `validate.py` checks that the codes match the current translations.

## Fields based on the MIT AI Risk Initiative

These fields follow the MIT AI Risk Initiative's AI Governance Mapping project, which codes governance documents for legislative status, the 24 subdomains of the MIT AI Risk Domain Taxonomy, and actor types.

- `doc_legislative_status` in `mandates.csv` applies MIT's three categories to each document through its `doc_type`. `hard_law` is a statute, binding decision, or executive order. `soft_law` is a policy paper or budget document, which sets out government policy without binding force. `other` is a press release, speech, briefing note, public notice, report, web page, or news article.
- `legislative_status` in `activities.csv` is set only for agreements, because an agreement can add a task to a unit's mandate. Memoranda, letters of intent, joint statements, and codes of practice are `soft_law`. USA-A036, a cooperative research and development agreement, is `other` because it is a contract and not a policy instrument. Every other activity is `not_applicable`.
- The `risk_<value>` columns have one column for each MIT risk subdomain, such as `risk_4_3` for subdomain 4.3. A column is `true` where the passage or activity addresses that risk itself. Following MIT's scoring note, a general reference to safety, risk, or governance does not count. MIT scores whole documents from 1 to 3, but this dataset uses true or false because its records are single passages or quotes. `risk_4_3_cyber` and `risk_4_3_weapons` split subdomain 4.3, and `risk_4_3` alone marks other mass harm, such as national security risks in general.
- The `target_<value>` columns have one column for each of the seven actor types on the MIT AI Risk Initiative's AI Ecosystem Actors pages. A column is `true` where the passage or activity is aimed at that actor's models, conduct, obligations, or decisions. These pages split AI developers into general-purpose and specialized. The definitions in `codes.csv` quote those pages and give each page's address. The unit itself is never a target. Research grants and the research community have no target, because MIT's types do not include researchers.
- Claude coded risk and target columns for every passage and activity from its text, and a second coder has not yet checked them.

## What the true or false columns mean

- In `mandates.csv`, `doc_unit_<unit_id>` is `true` where the document covers that unit, and `doc_citation_<code>` where the citation pattern matches the document title.
- In `mandates.csv`, `unit_<unit_id>` is `true` where the passage applies to that unit, and `function_<code>`, `framing_<code>`, and `citation_<code>` where the passage has that code.
- In `activities.csv`, `function_<code>` and `framing_<code>` are `true` where the record has that code, `partner_<unit_id>` where that unit is a partner, `excluded_<reason>` where the record is excluded for that reason, and `source_language_<code>` where a source is in that language.

## Values in `lists.csv` by `list_type`

| `record_type` | `list_type` | value |
| --- | --- | --- |
| `unit` | `parent_body` | body the unit sits in or under |
| `document` | `issuer` | issuing body |
| `activity` | `actor_named` | how the source names the actor |
| `activity` | `publisher` | publisher of the source |
| `activity` | `additional_source_url` | URL of a further source |
| `activity` | `other_partner` | name of a partner that is not a unit |
| `activity` | `developer` | AI developer named |
| `activity` | `model_tested` | model named as tested |
| `network_role` | `publisher` | publisher of the role's source |

## Columns used by each `figure_type` in `unit_figures.csv`

- Budget rows use `value` for the amount, and `currency`, `budget_kind`, `budget_scope`, `period_start`, and `period_end`.
- Staff rows use `value` for the count, and `count_type` and `staff_scope`.
- All rows use `date`, `date_precision`, `source_type`, `passage_id` or `source_url`, `evidence_quote`, `quote_language`, `quote_translation_en`, and `quote_check`.

## Definitions of selected categories

- `announced_by` is `head_of_government` where the head of government announced the unit, `collective_executive` where an administration, commission, or council did, `minister_or_agency` where a minister or agency did, and `not_applicable` for Kenya. It is coded from the source of the unit's announcement milestone. Korea's is coded from the ministry's launch release (KOR-M04), which records the president's commitment.
- `access_level` is `unreleased_model` only where the source says the testing came before deployment or release, and `released_model` for testing of a publicly available model. `methods_only` means sharing evaluation methods without testing. `unclear` means the source does not say whether testing came before release, as with anonymized models or "early access". `none` means no model testing.
- `agreement_form` is `multilateral` for an agreement with more than one counterpart signed as one instrument. These are EU-A014 (the general-purpose AI code of practice), JPN-A002, and KOR-A001. Other agreements are `bilateral`.
- `access_reading` in `mandates.csv` is `model_access` where the passage gives or describes access to AI models for the unit, and `testing_before_release` where it refers to evaluation before deployment or release. `release_timing_unclear` means it refers to evaluation that could be before release but does not say so. `none` means the match is unrelated, such as "safe development and deployment of AI". `not_matched` means the passage did not match the search pattern.
- `build_type` says how the unit is built. The unit can be a new dedicated unit, an existing body designated as the institute, a coordinator of existing agencies, or a Network seat without a unit.
- `araujo_2024_class` is the classification in Araujo et al. (2024), *Understanding the first wave of AI safety institutes*. Units founded after October 2024 are `not_classified`.
- In `activities.csv`, `date_precision` is `day_or_month` for dates on the first of a month, which may be month-level dates. `on_or_before` means the activity happened by that date, such as KOR-A013, whose agreement a joint statement of November 2, 2025, already describes as being implemented.
- `quote_check` is `full_source` when the quote was found in the full source page or document, opened in November 2026. `matches_passage` means the quote is identical to a passage in `mandates.csv`, or, in `candidates.csv`, to one in `candidate_passages.csv`. `matches_activity` means it is identical to an activity quote. A `matches_passage` or `matches_activity` row inherits the check of the record it matches. `site_blocked` means the source site refuses automated access, so the quote needs a manual check. `not_yet_checked` means the checking tool could not open the page, so the quote has not yet been checked.
- `parent_powers_over_developers` is `yes` where a source shows that a body above the unit holds a legal power to require action from AI developers, and `parent_powers_holder` names that body. It is `not_found` where no such source was found, `not_checked` where the sources were not searched for it, and `not_applicable` for Kenya, which has no unit.
- `statutory_powers_over_developers` is `true` where a statute gives the unit itself such a power. It is `false` both where a statute gives the power to another body and where no statute was found, and `unit_evidence.csv` says which.

## Reading `unit_evidence.csv`

- One row per unit and field, or per unit and parent body. The fields covered are `network_member`, `five_eyes`, `legal_basis_type`, `statutory_powers_over_developers`, `parent_powers_over_developers` (whose row also supports `parent_powers_holder`), `build_type`, `araujo_2024_class`, and `parent_body`.
- Other unit columns need no row. `jurisdiction` and `unit_name` are labels, and the official names and renames are in `milestones.csv`. `in_scope` is `false` only for Kenya, which has no unit. `announced_date`, `instrument_date`, and `active_date` come from `milestones.csv`, and `budget_status` and `staff_status` from `unit_figures.csv`.
- `dataset_record` rows point to a record in the dataset through `record_table`, which is `milestones` (`milestone_id`), `passages` (`passage_id` in `mandates.csv`), `documents` (`doc_id` in `mandates.csv`), or `activities` (`activity_id`). The quote is in that record.
- `source` rows give their own `source_url`, exact `evidence_quote`, and `quote_check`. For long pages, `location` gives the section or table row where the quote is.
- `not_found` rows mean the dataset's sources were searched and nothing supports a positive value, so the value is `false`, `not_found`, or `not_classified`. `not_checked` and `not_applicable` rows match those values in `units.csv`.
