# Strata

An interactive chart analysis workspace. Python 3.11+ and a modern browser are enough. No pip packages or Node installation are required. No API key is needed for XAU/USD or the included TradingView indicator.

## Start

Extract the entire ZIP. Open a terminal in the folder containing app.py.

- Windows users can double-click Start.bat or run `py app.py --open`.
- macOS and Linux users can run `python3 app.py --open`.

The default local address is http://127.0.0.1:3000. If busy, add `--port 3100`. Keep the terminal running. Press Ctrl+C to stop. The built-in server is for individual use on a trusted machine. Keep the default loopback binding for local use.

## Deploy online (Netlify and GitHub)

This distribution keeps the original Python implementation and adds equivalent
Node serverless handlers for Netlify. The original local start commands still work.

1. Create a GitHub repository, then upload all files in this folder (not just the ZIP).
2. In Netlify, choose **Import an existing project**, select GitHub, authorize the
   repository, and select the main branch. The root `netlify.toml` sets the build
   command, publish folder, and functions directory automatically. No API key is
   required for the bundled demo or the public feeds.
3. Review the deploy log and test the published dashboard. Each push to the linked
   main branch will trigger a new deploy.

The hosted version uses `/analyze` and `/gold` serverless endpoints, rather than
running a persistent Python process. Gold sampling happens only on browser
requests, and function instances may be recycled. Browser storage maintains
the sample history for that browser; cross-user and cross-instance history is
not guaranteed. Public feeds may be delayed, unavailable, or restricted by the
provider. The backup candle histories are explicitly labeled saved snapshots.
CSV data sent to the online analysis endpoint is processed in memory; do not
upload confidential data. No broker connection or real orders are placed.

## Host the Python implementation separately (optional)

To run the original Python analysis engine on a persistent web hosting provider,
deploy this repository as a Python web service or Docker container. Install
`requirements.txt` and start with:

```sh
gunicorn --workers 1 --threads 4 --timeout 30 --bind 0.0.0.0:$PORT wsgi:application
```

Set PORT if the hosting service does not provide it (8000, for example). The included
Dockerfile provides the same process. The Python service serves both the dashboard
and its API, so it works as a standalone alternative deployment. For private/local
use, prefer the original loopback startup command. The public application has no
user account system; keep sensitive charts and trading information private.

## Verification

Run `python -m unittest discover -q` for the Python suite, then
`node tests/netlify-parity.mjs` for comparison of offline Netlify analysis against
the original Python code. Run `node scripts/build.mjs` to create the Netlify
publish directory.

## Live XAU/USD and alerts

Strata opens on its own spot gold chart. No account or API key is required. The server requests public Gold API quotes about every 20 seconds while the app is in use. The browser checks for updates about every 15 seconds and can request a quote directly if needed. Only distinct provider timestamps are included. This is a sampled feed. It can miss highs, lows and fast moves, and prices can differ from a broker.

- The last candle is forming. A quote in the next minute closes it. You need at least 12 consecutive completed one-minute bars, typically about 12 minutes from a cold start. A new swing and breakout can take longer. A missing minute resets the sequence. A flat or unavailable feed cannot produce a new signal.
- When a new qualifying candle closes, the chart shows the latest BUY or SELL and the corresponding entry, stop loss and take profit. These levels remain as a historical reference. Click a recent signal to see its levels, then choose **Show latest signal** to return.
- In-app alerts are on by default. Use **Alerts** to enable sound or browser notifications, grant permission if prompted and choose **Test alert**. Click **Recent alerts** to see the last 50 deliveries. Sound may require a click after a reload. Browser notifications generally require HTTPS or localhost and a top-level browser tab.
- Leave the app running and the tab open. Monitoring continues when another market is selected. **Pause** freezes the chart. Use **Alerts** to mute notifications. A suspended or sleeping tab, lost connection or closed app can miss alerts. Strata does not send historical alerts when it starts. Browser storage holds preferences, up to 1,500 public samples and recent alerts. Server memory holds a rolling sample cache and polling stops after about three minutes without requests.

### TradingView alerts when Strata is closed

1. Open your preferred XAUUSD feed on TradingView using regular candles, for example a 1-minute chart.
2. Select **Alerts → Use on TradingView** in Strata. Copy the included Strata-XAUUSD.pine source into a new indicator in TradingView Pine Editor, save it and select **Add to chart**.
3. Select **Create alert**, pick the Strata indicator and choose **Any alert() function call**. Select your delivery channels and create the alert. The script sends direction, symbol, timeframe, entry, stop and target once at the close of each qualifying bar.
4. TradingView runs its own alert until expiry, subject to your account, plan and data permissions. Recreate it after changing script inputs or timeframe. This script uses TradingView candles, so signals can differ from the sampled chart. Do not run both notification sources if you want only one source.

## Trade plan

COMEX gold futures are also available under Gold futures. Use **Markets** or press **/** to change the symbol. On larger screens the searchable watchlist stays visible. Click the pencil to add a horizontal price level, draw a trend line or measure price change. Drawings reset when the chart changes. Toggle **Trade plan** to hide or show its chart overlays.

- **BUY** requires bullish structure and a candle close above the previous five highs and the EMA. **SELL** requires bearish structure and a close below the previous five lows and the EMA. The 20-bar EMA starts at the first close. A new qualifying bar on auto-refresh produces a notice in the visible workspace.
- In the live XAU/USD view, **Wait** means no confirmed signal is available yet. On other charts, **Wait** shows a conditional watch level at the highest high or lowest low of the last five bars. It updates on each close. If no break has established structure yet, the EMA estimates which direction to watch. The projected trade is not active.
- For qualifying bars, entry is the closing price. The stop is 1.5 times the mean true range of up to 14 bars from entry. The target is twice the stop distance. On a wait setup, both are provisional and measured from the trigger. No plan is shown when risk cannot be estimated.
- Open **Signal log → View buy and sell signals** to inspect historical entries and reference prices. The chart triangles show qualifying bars. The live spot plan card describes the last or selected confirmed signal. Results are a rule-based study. They do not track fills or exits, simulate execution costs or predict returns. The reward-to-risk setting is not a success rate. Check the provider timestamp, spread, session, tick size and your own risk limits. No orders are sent.
- **Trade plan** on a TradingView chart switches to Strata's own data source where supported. Third-party embedded charts cannot display Strata overlays directly. Prices from different exchanges or providers may differ.

## Mark a TradingView screenshot

Choose **Screenshot**, paste an image or drag a PNG, JPEG or WebP onto the page. Export one candlestick pane with solid teal/green and red candles, standard upward price scale and a minimum of 13 visible candles. Use bodies at least three pixels wide, preferably wider. File limit is 15 MB. Large images are scaled down to fit 3200 × 2400.

- Strata estimates candle bodies and wicks by color, shape and horizontal spacing. It analyzes the detected sequence automatically, excluding the last potentially open candle by default. The original bitmap stays in the browser. Only candle coordinates and chart settings are posted to Python.
- Turn on **Show detected candles**. Yellow boxes show wick ranges and small crossbars show closes. Missing bars, annotations, thick indicators, volume panes, ambiguous wicks, compression and custom themes can cause errors. The app can misread a chart even without a warning. Use **Crop area** to select the price pane, or **Pick colors** and select the up and down bodies. Crop limits analysis, while exported images still include the full original view.
- Strata attempts to read the right-hand price axis locally. It needs at least four consistent labels on a linear scale. Check the inferred values against the original labels, especially for decimal separators. When uncertain, use **Set prices**. Click two known heights from top to bottom and enter their prices. This assumes a linear price axis. Numeric labels are estimates. Use CSV for exact price data. On a log chart skip calibration and avoid interpreting band width and EMA values.
- Turn layers on or off, click a break for its candle, or compare with **Original**. Save a copy with **Save PNG**. SW marks a possible sweep, and FVG marks a remaining gap. Some labels are omitted to avoid overlap. Candle numbers refer to detected bars. Approximate detections can create or hide signals.
- Line charts, hollow candles, multi-panel images without a crop and nonstandard chart types are unsupported. Screenshot analysis is static. It cannot synchronize a picture with a price feed.

## Markets and streaming

Open **Markets** to search 120 instruments or enter a Yahoo ticker or a TradingView EXCHANGE:SYMBOL code. Choose **Analyze** to load Strata history and overlays, or **TradingView** for a separate embedded provider widget. TradingView controls quotes, market permissions and exchange delays. If embeds are restricted, use the external chart link. No TradingView credentials are needed by Strata.

- Gold futures (GC=F) and gold ETF (GLD) are separate from spot gold (XAU/USD). For optional silver history inside Strata choose **Connect** with a Twelve Data key entitled for that symbol. The key lives only in this browser tab, is used directly with Twelve Data and can be cleared in the same dialog. Refresh costs API requests. A paid plan may be necessary. No credentials are packaged.
- Other market history comes from the public Yahoo Finance chart endpoint. This unofficial feed may be delayed, restricted, rate limited, changed or unavailable. Check data terms and candle dates. Bundled historical fallback files for the watchlist use **Saved snapshot** when the provider is unreachable. These are static data. Check the last bar timestamp. Spot gold never substitutes a futures or demo price.
- Outside the sampled gold view, Strata checks the active external market every 60 seconds while the workspace is visible. Click the refresh interval to pause. Historical endpoints can update less often. The primary price is the last included bar close. The footer shows its UTC opening timestamp. Interval checks exclude recent bars by elapsed time, not by exchange calendar. Four-hour Yahoo buckets use UTC boundaries and can contain fewer than four hours at session edges. Sessions, adjustments and delays may differ from your broker.
- Under **Data source → Coinbase**, Strata also attempts a separate WebSocket ticker for Bitcoin, Ethereum and Solana. Only a recent timestamped quote is labeled live. Pausing candle refresh leaves the separate ticker active. The ticker is informational and never confirms a break. Market and widget access require network connectivity.

## Bring a chart

1. Export your chart's candles from your broker or charting platform as CSV. Include at least 20 bars, preferably 200 or more. Exclude the open bar. Use the same symbol, venue, session and timeframe as your original chart.
2. Click **Import CSV**, choose your file and select **Analyze chart**. The example.csv file contains simulated BTC/USD candles. The example download in the import panel exports the currently loaded candles.
3. Select a signal to find its confirming bar, or open **Signal log** to inspect older breaks. Drag horizontally, scroll to zoom, double-click to reset. On touch screens use the plus and minus controls. Use the sliders button to adjust swing sensitivity.
4. The download button exports all confirmed breaks as CSV or the complete analysis as JSON. JSON rows are arrays of UTC epoch seconds, open, high, low, close and volume. Event indices are zero-based.

CSV analysis reads numeric candles. The separate Screenshot tool estimates candle positions from images. There is no screen recording. It never connects to a trading account or places orders. Data posted to the Python process stays in memory for the request. The browser holds the current chart until reload or replacement. Use the local version to keep files on your own computer.

### CSV format

UTF-8, comma, semicolon or tab separated. Use decimal points and no thousands separators. The header is case-insensitive.

```csv
time,open,high,low,close,volume
2025-04-01T00:00:00Z,90000,90500,89600,90300,242
2025-04-01T04:00:00Z,90300,91100,90100,90850,317
```

Use unique candle opening times in ISO format or modern Unix seconds or milliseconds. Timestamp, datetime and date are aliases for time. A separate date and time pair also works. Naive dates use UTC. Volume is optional and defaults to zero. Supply 20–20,000 rows under 5 MB with positive prices. The app sorts rows, estimates the base interval from median spacing, and can combine bars into larger UTC buckets. Imported partial buckets are included. Missing candles are not interpolated. Verify irregular sessions and partial periods before using signals. Prefer original timeframes for session-based instruments.

### Other data

- **Demo data** is deterministic synthetic practice data, unrelated to actual prices.
- **Coinbase** requests a snapshot of available closed candles for BTC/USD, ETH/USD or SOL/USD from the public Coinbase Exchange candles API. Select the pair again to refresh. Your browser requests the pair and granularity directly, with a Python server fallback if the request fails. Availability, delays, gaps and rate limits depend on Coinbase and your network. Four-hour bars combine complete UTC groups of hourly candles, so fewer bars are available. Check the timestamp in the footer. Each timeframe uses its own available history.

## Analysis rules

- A swing uses three bars on each side by default. The last tied extreme wins. Labels are drawn at pivots, which are only known after the right window closes. HH, LH, HL, LL, EH and EL compare a pivot to the preceding same-kind pivot.
- A close strictly above the latest confirmed high or below the latest confirmed low breaks that pivot once. A new same-side swing replaces the old candidate. The initial break sets the bias and is labeled BOS. Another break in that direction is a break of structure (BOS). An opposite break is a change of character (CHoCH) and flips the bias. Candles with only a wick through the level do not count.
- Support is the most recent confirmed low below the latest close. Resistance is the most recent confirmed high above it. Bands use ±35% of the mean true range of the last 14 bars. Hover the sidebar values for counts of nearby same-side pivots. The sparkline covers up to 42 closing prices.
- Optional overlays include the first wick sweep closing back inside a pivot, the remaining unfilled portions of three-bar fair value gaps, and a 20-bar EMA seeded with the first close.
- Panning does not rerun the analysis. Levels, gaps and the sidebar describe the latest dataset. These retrospective overlays are not a historical simulation. Zoom in to separate dense labels. Price action definitions vary and these rules are heuristics, not forecasts or trading recommendations.

## Project

- spotfeed.py and web/gold.js collect quotes and deliver XAU/USD alerts. Strata-XAUUSD.pine runs separately on TradingView.
- strategy.py calculates signal history and the latest plan. web/plan.js draws both SVG and screenshot overlays. web/scale.js reads simple price labels locally.
- web/catalog.js is the browser copy of instruments.json. The order of non-null finance symbols matches the numbered snapshots. Append new entries rather than reordering them.

- app.py serves static assets and POST /analyze.
- analysis.py contains parsing, aggregation and structure rules.
- screen.py validates and inverts image coordinates. web/detect.js and web/studio.js handle detection and markup.
- feeds.py and instruments.json define the Yahoo adapter and instrument catalog. web/watch.js handles the market picker, widget, spot adapter and ticker.
- markets.py provides the simulation and public market adapter.
- web/ contains the interface, SVG chart and bundled Inter variable font under the included SIL Open Font License.
- test_strata.py covers import, aggregation, swing confirmation, break direction, gap fills, constant prices and demo frames.

Run `python3 -m unittest -v` in this directory to test offline.
