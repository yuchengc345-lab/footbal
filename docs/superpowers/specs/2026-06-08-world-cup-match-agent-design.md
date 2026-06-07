# World Cup Match Analysis AI Agent Design

## Summary

Build a local AI agent for pre-match football analysis, focused first on World Cup single-match previews. The agent will analyze public information about team strength, likely lineups, injuries, tactics, recent form, and match context, then produce a total-goals probability distribution: `0`, `1`, `2`, `3`, `4`, and `5+` goals.

The MVP prioritizes single-match analysis. Betting-style interpretation is secondary: the system may explain whether the distribution leans toward a low- or high-goal match, but it will not provide automated betting, guaranteed-profit claims, or staking advice.

## Goals

- Support a single pre-match analysis flow for two football teams.
- Focus the MVP on World Cup matches while keeping the data model general enough for future Champions League or league matches.
- Use public web sources for likely lineups, injuries, match previews, recent form, and tactical context.
- Produce a structured total-goals probability distribution for `0`, `1`, `2`, `3`, `4`, and `5+`.
- Provide a two-layer report: concise summary first, expandable detailed reasoning second.
- Preserve source traceability so users can see which public information influenced the analysis.
- Use a hybrid model: a statistical baseline plus constrained LLM adjustments.
- Expose the analysis through a backend API and a local web UI.

## Non-Goals

- No automatic betting or staking recommendations in the MVP.
- No promise of guaranteed profitability.
- No full odds-arbitrage engine.
- No batch schedule analysis in the MVP.
- No long-term backtesting dashboard in the MVP.
- No paid sports-data API dependency in the MVP.
- No assumption that the LLM can freely invent final probabilities without model constraints.

## Product Shape

The MVP will be a local web application backed by an API service.

The web UI is the main user-facing surface. It lets the user enter a match, trigger analysis, and inspect the resulting probability distribution, sources, key factors, model adjustments, confidence, and risks.

The backend API owns the agent pipeline. It performs public search, source extraction, feature building, baseline modeling, LLM adjustment, calibration, and report composition.

## User Flow

1. The user opens the local web UI.
2. The user enters:
   - Team A
   - Team B
   - Match date
   - Competition name
3. The user may optionally enter:
   - Market line, such as total goals 2.5
   - Preferred source URLs
   - Manual notes, such as confirmed lineup or injury information
4. The UI calls `POST /analyze-match`.
5. The backend runs the analysis pipeline.
6. The UI displays:
   - Total-goals probability distribution
   - Short conclusion
   - Confidence score
   - Key factors
   - Source list
   - Expandable detailed reasoning
   - Risks and data gaps

## Architecture

Use a modular research pipeline:

1. Match Input
2. Public Search
3. Source Extraction
4. Football Feature Building
5. Hybrid Goal Model
6. Report Output

### Backend Modules

#### Search Collector

Generates search queries from the match input and retrieves public sources. Query examples include:

- `<team A> <team B> predicted lineup`
- `<team A> injury news`
- `<team B> injury news`
- `<team A> <team B> match preview`
- `<team A> <team B> probable XI`
- `<team A> <team B> tactical preview`

The collector returns candidate sources with URL, title, snippet, retrieval timestamp, and source type where available.

#### Source Extractor

Reads selected pages and extracts structured football facts. The extractor should preserve citation metadata for each fact:

- Source URL
- Source title
- Retrieval timestamp
- Extracted summary
- Fact type
- Confidence label

Important fact types include:

- Likely lineup
- Confirmed lineup, if available
- Injury or suspension
- Recent form
- Tactical setup
- Match tempo expectation
- Rotation or fatigue
- Competition stage
- Weather or venue context, if available

#### Feature Builder

Transforms extracted facts into analysis features usable by the model and report.

Feature groups:

- Team attacking strength
- Team defensive strength
- Recent scoring and concession trend
- Expected match tempo
- Lineup strength changes
- Key attacker or defender availability
- Tactical matchup
- Competition pressure, such as knockout caution
- Data completeness
- Source conflict level

#### Goal Model

Builds a total-goals probability distribution in two stages.

First, it creates a statistical baseline. The MVP can use a simplified Poisson-style approach:

- Estimate each team's expected goals from available team strength, recent goals, recent concessions, and match context.
- Combine team expectations into a total-goals expectation.
- Convert the total expectation into probabilities for `0`, `1`, `2`, `3`, `4`, and `5+`.

Second, it applies constrained LLM adjustment items. The LLM does not directly produce final probabilities. It proposes structured adjustments:

- Direction: increase, decrease, or reshape goal expectation
- Suggested magnitude
- Football reason
- Supporting facts and sources
- Confidence

The backend validates and caps adjustments before applying them. This prevents one weak source or speculative story from dominating the final distribution.

#### Report Composer

Creates the final structured response for the UI.

The response includes:

- Match metadata
- Probability distribution
- Short summary
- Confidence score
- Key positive and negative goal-pressure factors
- Baseline explanation
- LLM adjustment list
- Source list
- Source conflicts
- Data gaps
- Risk notes

## Data Source Strategy

The MVP uses public web sources rather than paid sports-data APIs.

### Core Sources

The system should search for:

- Predicted lineups
- Probable XIs
- Injury and suspension news
- Match previews
- Tactical previews
- Recent form summaries
- Team news

### Cross-Validation

For important facts, the system should attempt to find at least two sources. If sources conflict, the fact should be marked as uncertain instead of treated as confirmed.

Examples:

- Two different predicted lineups disagree on a starting goalkeeper.
- One preview says a striker is injured while another says he is fit.
- Tactical previews disagree on whether a team will press high or defend deep.

Source conflicts should lower confidence and appear in the report.

### Fallback Behavior

If reliable lineup or injury information is unavailable, the system should fall back to baseline features:

- Recent scoring form
- Recent goals conceded
- Team-level strength assumptions
- Competition stage
- Venue or neutral-site context

The final report should state that the analysis has lower confidence due to missing information.

### Chrome Role

Chrome is not a core dependency for the MVP. The default flow uses backend public search and extraction. Chrome can be added later as an assisted browsing fallback when public pages require browser state or are difficult to parse.

## Model Design

The model output is the total-goals probability distribution:

- `0 goals`
- `1 goal`
- `2 goals`
- `3 goals`
- `4 goals`
- `5+ goals`

### Statistical Baseline

The baseline should be deterministic and testable. Given the same structured features, it should produce the same baseline distribution.

The MVP baseline can be intentionally simple:

- Use default team-strength priors when data is sparse.
- Adjust for recent scoring and conceding form when available.
- Adjust for competition stage and expected match caution.
- Convert total expected goals into a Poisson-style distribution.

### LLM Adjustment

The LLM is used for football-context interpretation, not unrestricted probability generation.

Allowed adjustment examples:

- A key central defender missing may increase the opponent's scoring expectation.
- A team missing its main striker may lower its scoring expectation.
- A knockout-stage match between cautious teams may reduce tempo.
- A tactical mismatch on the wings may increase chance creation.
- Heavy rotation may increase uncertainty.

Each adjustment must include:

- Direction
- Magnitude
- Reason
- Evidence
- Confidence

The backend applies caps and normalizes the final probabilities so the distribution sums to 100%.

## API Design

### `POST /analyze-match`

Starts a single-match analysis.

Request fields:

- `team_a`
- `team_b`
- `match_date`
- `competition`
- `market_line`, optional
- `source_urls`, optional
- `manual_notes`, optional

Response fields:

- `analysis_id`
- `status`
- `match`
- `probabilities`
- `summary`
- `confidence`
- `key_factors`
- `risks`
- `sources`
- `baseline`
- `adjustments`
- `data_gaps`

The MVP may return the final result synchronously if analysis is fast enough. If web retrieval is slow, the same endpoint may return a pending status and the UI can poll `GET /analysis/{id}`.

### `GET /analysis/{id}`

Returns a previous or in-progress analysis result.

### `GET /health`

Returns API service health.

## Web UI Design

The MVP UI should have one main analysis page.

Required sections:

- Match input form
- Analysis status
- Goal probability distribution
- Short summary
- Confidence score
- Key factors
- Source list
- Expandable detailed reasoning
- Risks and data gaps

The UI should emphasize the total-goals distribution, not betting instructions.

## Result Schema

The result should be structured enough for testing and later API reuse.

Example probability object:

```json
{
  "goals_0": 0.08,
  "goals_1": 0.22,
  "goals_2": 0.29,
  "goals_3": 0.23,
  "goals_4": 0.12,
  "goals_5_plus": 0.06
}
```

Probabilities are decimals from `0` to `1` and must sum to `1.0` within a small tolerance.

## Testing Strategy

Test coverage should focus on the pipeline boundaries.

Backend tests:

- Search query generation from match input
- Source extraction schema validation
- Feature builder behavior with complete, partial, and conflicting facts
- Baseline probability distribution sums to 1
- LLM adjustment validation and caps
- Report schema validation
- API request and response contract

Frontend tests:

- Match form validation
- Loading and error states
- Probability display
- Expandable detail sections
- Source list rendering

Fixture-based tests should use saved sample source snippets so tests do not depend on live web pages.

## Error Handling

The system should produce useful partial results when possible.

Examples:

- Search fails: return a clear error with retry guidance.
- Some sources fail: continue with available sources and show data gaps.
- Sources conflict: continue but lower confidence and list conflicts.
- LLM call fails: return baseline-only probabilities and mark the report as baseline-only.
- Probability validation fails: reject the adjustment and return the baseline with an internal warning.

## Future Extensions

- Batch match analysis.
- Historical backtesting.
- xG data integration.
- Odds and market calibration.
- Persistent database for sources and results.
- Chrome-assisted source capture.
- League and Champions League templates.
- Model performance tracking over time.

## Implementation Defaults

- Frontend framework: React with Vite.
- Backend framework: Python FastAPI.
- LLM integration: OpenAI-compatible chat completion client configured by environment variables.
- Search implementation: a provider interface with an initial public web search adapter and support for user-supplied source URLs.
- Analysis execution: `POST /analyze-match` returns synchronously for the MVP while still including `analysis_id`; the API shape can later support asynchronous polling through `GET /analysis/{id}` without changing the UI contract.
- First test fixtures: Argentina vs France and Spain vs Germany style fixture data, stored as local snippets so tests do not depend on live web pages.
