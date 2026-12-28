/**
 * Pulls your own YouTube analytics into this spreadsheet.
 * Everything is run from the "YouTube Analytics" menu in the sheet: connect the channel once, then refresh.
 * The channel has its own sign-in (a Google Cloud OAuth client), because Apps Script's cannot reach a Brand Account.
 * CLIENT_ID and CLIENT_SECRET are kept in Project Settings > Script Properties, never in this file.
 * Access is read-only for YouTube; it writes only to this spreadsheet.
 */

const SETTINGS = [
  // key, label, default, note
  ['maxVideos', 'Newest videos to include', 50, 'More videos make a refresh slower.'],
  ['openingSeconds', 'Opening length (seconds)', 5, 'Where "Still watching after opening" is measured.'],
  ['minLeft', 'Weak opening below', 0.75, 'Starting point, not a YouTube rule. Change it as you learn what is normal for you.'],
  ['minFeedRate', 'Weak Shorts feed rate below', 0.4, 'Starting point, not a YouTube rule. Engaged views divided by views in the Shorts feed.'],
  ['minSample', 'Small sample below (engaged views)', 100, 'Under this, treat percentages as hints.'],
];
const VIDEO_HEADERS = ['Video ID', 'Title', 'Type', 'Published', 'Length (s)', 'Views', 'Engaged views',
  'Average watched (s)', 'Average watched %', 'Minutes watched', 'Likes', 'Shares', 'Comments', 'Subscribers gained'];
const RETENTION_HEADERS = ['Video ID', 'Title', 'Position %', 'Second', 'Still watching %', 'Rank vs similar videos (0.5 = middle)'];
const TRAFFIC_HEADERS = ['Video ID', 'Title', 'Source', 'Views', 'Engaged views', 'Minutes watched', 'Average watched (s)'];
const REPORT_HEADERS = ['Video', 'Type', 'Published', 'Length (s)', 'Views', 'Engaged views', 'Engaged rate',
  'Average watched %', 'Your average for this type', 'Still watching after opening', 'Seconds until half left',
  'Shorts feed views', 'Shorts feed engaged rate', 'What to check'];
const METRICS = ['views', 'engagedViews', 'averageViewDuration', 'averageViewPercentage', 'estimatedMinutesWatched',
  'likes', 'shares', 'comments', 'subscribersGained'];

function onOpen() {
  SpreadsheetApp.getUi().createMenu('YouTube Analytics')
    .addItem('Connect channel', 'connectChannel')
    .addItem('Refresh now', 'refresh')
    .addItem('Turn on daily refresh', 'turnOnDailyRefresh')
    .addItem('Turn off daily refresh', 'turnOffDailyRefresh')
    .addToUi();
}

const YOUTUBE_SCOPES = ['https://www.googleapis.com/auth/youtube.readonly', 'https://www.googleapis.com/auth/yt-analytics.readonly'];

/** Opens the sign-in link, or says what is still missing. Run it from the sheet's menu, not the editor. */
function connectChannel() {
  const { id, secret } = client_();
  let body;
  if (!id || !secret) {
    body = `<p>In Apps Script, open Project Settings and add two Script Properties: <b>CLIENT_ID</b> and <b>CLIENT_SECRET</b>.</p>
      <p>The OAuth client in Google Cloud needs this authorized redirect URI:</p>
      <textarea readonly rows="4" style="width:100%" onclick="this.select()">${redirectUri_()}</textarea>`;
  } else {
    const state = ScriptApp.newStateToken().withMethod('finishConnect').withTimeout(3600).createToken();
    const url = 'https://accounts.google.com/o/oauth2/v2/auth?' + encode_({
      client_id: id, redirect_uri: redirectUri_(), response_type: 'code', scope: YOUTUBE_SCOPES.join(' '),
      access_type: 'offline', prompt: 'select_account consent', state });
    body = `<p>Sign in, then choose the <b>channel</b> you want in this sheet, not your email.</p>
      <p><a href="${url.replace(/&/g, '&amp;')}" target="_blank" rel="noopener">Choose channel</a></p>
      <p>Then come back, close this box and use Refresh now.</p>`;
  }
  SpreadsheetApp.getUi().showModalDialog(
    HtmlService.createHtmlOutput(`<div style="font-family:Arial;font-size:14px">${body}</div>`).setWidth(460).setHeight(240), 'Connect channel');
}

/** Google sends the browser here after the channel is chosen. */
function finishConnect(request) {
  const code = request.parameter.code;
  if (!code) return HtmlService.createHtmlOutput('Not connected. Close this tab and try Connect channel again.');
  const token = token_({ grant_type: 'authorization_code', code, redirect_uri: redirectUri_() });
  if (!token.refresh_token) throw new Error('Google sent no refresh token. Try Connect channel again.');
  PropertiesService.getUserProperties().setProperty('REFRESH_TOKEN', token.refresh_token);
  accessToken_ = token.access_token;
  return HtmlService.createHtmlOutput('Connected. Close this tab, go back to the sheet and choose Refresh now.');
}

function client_() {
  const properties = PropertiesService.getScriptProperties();
  return { id: (properties.getProperty('CLIENT_ID') || '').trim(), secret: (properties.getProperty('CLIENT_SECRET') || '').trim() };
}

function redirectUri_() { return `https://script.google.com/macros/d/${ScriptApp.getScriptId()}/usercallback`; }

function encode_(params) {
  return Object.keys(params).filter(key => params[key] !== undefined)
    .map(key => `${key}=${encodeURIComponent(params[key])}`).join('&');
}

function token_(fields) {
  const { id, secret } = client_();
  const response = UrlFetchApp.fetch('https://oauth2.googleapis.com/token', {
    method: 'post', payload: { client_id: id, client_secret: secret, ...fields }, muteHttpExceptions: true });
  const answer = JSON.parse(response.getContentText());
  if (response.getResponseCode() === 200) return answer;
  if (answer.error === 'invalid_grant') throw new Error('The channel sign-in has expired. Use Connect channel in the sheet menu again.');
  throw new Error(`Google sign-in failed: ${answer.error_description || answer.error}`);
}

let accessToken_;
function get_(url, params) {
  if (!accessToken_) {
    const saved = PropertiesService.getUserProperties().getProperty('REFRESH_TOKEN');
    if (!saved) throw new Error('No channel connected yet. Use Connect channel in the sheet menu first.');
    accessToken_ = token_({ grant_type: 'refresh_token', refresh_token: saved }).access_token;
  }
  const response = UrlFetchApp.fetch(`${url}?${encode_(params)}`, {
    headers: { Authorization: 'Bearer ' + accessToken_ }, muteHttpExceptions: true });
  const answer = JSON.parse(response.getContentText());
  if (response.getResponseCode() !== 200) throw new Error((answer.error && answer.error.message) || 'YouTube did not answer.');
  return answer;
}
function youtube_(resource, params) { return get_('https://www.googleapis.com/youtube/v3/' + resource, params); }

function turnOnDailyRefresh() {
  turnOffDailyRefresh();
  ScriptApp.newTrigger('refresh').timeBased().everyDays(1).atHour(2).create();
  SpreadsheetApp.getActive().toast('This sheet will refresh once a day.');
}

function turnOffDailyRefresh() {
  ScriptApp.getProjectTriggers()
    .filter(t => t.getHandlerFunction() === 'refresh')
    .forEach(t => ScriptApp.deleteTrigger(t));
}

function refresh() {
  const book = SpreadsheetApp.getActive();
  const settings = readSettings_(book);
  // Everything is fetched before anything is written, so a failed refresh leaves the last data in place.
  const data = fetchAll_(settings.maxVideos);
  writeTable_(book, 'Videos', VIDEO_HEADERS, data.videos, { 1: '@', 2: '@', 4: 'yyyy-mm-dd', 9: '0.0%' });
  writeTable_(book, 'Retention', RETENTION_HEADERS, data.retention, { 1: '@', 2: '@', 3: '0%', 4: '0.0', 5: '0.0%', 6: '0.00' });
  writeTable_(book, 'Traffic', TRAFFIC_HEADERS, data.traffic, { 1: '@', 2: '@' });
  writeReport_(book, data.videos.length);
  const missing = data.problems.length ? ' Not available: ' + data.problems.join('; ') : '';
  book.getSheetByName('Settings').getRange('B1').setValue(
    `${data.channel}, ${data.videos.length} videos, ${new Date().toISOString().slice(0, 16).replace('T', ' ')} UTC.${missing}`);
  book.toast(`Updated ${data.videos.length} videos.`);
}

function readSettings_(book) {
  let sheet = book.getSheetByName('Settings');
  if (!sheet) {
    sheet = book.insertSheet('Settings');
    sheet.getRange(1, 1, 1, 2).setValues([['Last refresh', 'Not yet']]);
    sheet.getRange(3, 1, 1, 3).setValues([['Setting', 'Value', 'Note']]).setFontWeight('bold');
    sheet.getRange(4, 1, SETTINGS.length, 3).setValues(SETTINGS.map(s => s.slice(1)));
  }
  const values = sheet.getRange(4, 2, SETTINGS.length, 1).getValues();
  const settings = {};
  SETTINGS.forEach((s, i) => {
    const value = values[i][0];
    if (typeof value !== 'number' || !(value > 0)) throw new Error(`Settings: "${s[1]}" must be a number above 0.`);
    settings[s[0]] = value;
  });
  return settings;
}

function fetchAll_(maxVideos) {
  const channel = (youtube_('channels', { part: 'snippet,contentDetails', mine: true }).items || [])[0];
  if (!channel) throw new Error('The account you chose has no YouTube channel. Use Connect channel again and pick the channel itself.');
  const problems = [];
  const today = new Date().toISOString().slice(0, 10);
  const query = options => get_('https://youtubeanalytics.googleapis.com/v2/reports',
    { ids: 'channel==MINE', startDate: '2005-02-14', endDate: today, ...options }).rows || [];

  const ids = [];
  let pageToken;
  do {
    const page = youtube_('playlistItems', { part: 'contentDetails',
      playlistId: channel.contentDetails.relatedPlaylists.uploads, maxResults: 50, pageToken });
    (page.items || []).forEach(item => ids.push(item.contentDetails.videoId));
    pageToken = page.nextPageToken;
  } while (pageToken && ids.length < maxVideos);
  ids.splice(maxVideos);

  const videos = [], retention = [], traffic = [];
  for (let i = 0; i < ids.length; i += 50) {
    const batch = ids.slice(i, i + 50);
    const stats = {};
    query({ metrics: METRICS.join(','), dimensions: 'video', filters: 'video==' + batch.join(','), maxResults: 50, sort: '-views' })
      .forEach(row => { stats[row[0]] = row.slice(1); });
    const details = youtube_('videos', { part: 'snippet,contentDetails', id: batch.join(','), maxResults: 50 }).items || [];
    details.sort((a, b) => batch.indexOf(a.id) - batch.indexOf(b.id));
    details.forEach(video => {
      const id = video.id, title = video.snippet.title, seconds = seconds_(video.contentDetails.duration);
      const attempt = (what, work, fallback) => {
        try { return work(); } catch (error) { problems.push(`${what} for "${title}" (${error.message})`); return fallback; }
      };
      const filters = 'video==' + id;
      const types = attempt('type', () => query({ metrics: 'views', dimensions: 'creatorContentType', filters }), []);
      const [views, engaged, duration, percent, minutes, likes, shares, comments, subscribers] = stats[id] || METRICS.map(() => 0);
      videos.push([text_(id), text_(title), type_(types, seconds), new Date(video.snippet.publishedAt), seconds, views, engaged,
        duration, percent / 100, minutes, likes, shares, comments, subscribers]);
      attempt('retention', () => query({
        metrics: 'audienceWatchRatio,relativeRetentionPerformance', dimensions: 'elapsedVideoTimeRatio', filters }), [])
        .forEach(([position, watching, rank]) => retention.push([text_(id), text_(title), position, position * seconds, watching, rank]));
      attempt('traffic', () => query({
        metrics: 'views,engagedViews,estimatedMinutesWatched,averageViewDuration', dimensions: 'insightTrafficSourceType', filters }), [])
        .forEach(row => traffic.push([text_(id), text_(title), ...row]));
    });
  }
  return { channel: channel.snippet.title, videos, retention, traffic, problems };
}

/** YouTube reports the type only once a video has views; before that, length is the best available guess. */
function type_(rows, seconds) {
  const top = rows.slice().sort((a, b) => b[1] - a[1])[0];
  const name = top ? String(top[0]).toLowerCase() : '';
  if (name.includes('short')) return 'Short';
  if (name.includes('live')) return 'Live';
  if (name.includes('video')) return 'Long';
  return seconds <= 180 ? 'Short' : 'Long';
}

function seconds_(iso) {
  const [, d, h, m, s] = /^P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?$/.exec(iso) || [];
  return (+d || 0) * 86400 + (+h || 0) * 3600 + (+m || 0) * 60 + (+s || 0);
}

/** A leading apostrophe makes Sheets keep the value as text, so a title starting with "=" never runs as a formula. */
function text_(value) { return "'" + value; }

function writeTable_(book, name, headers, rows, formats) {
  const sheet = book.getSheetByName(name) || book.insertSheet(name);
  sheet.clearContents();
  const extra = rows.length + 1 - sheet.getMaxRows();
  if (extra > 0) sheet.insertRowsAfter(sheet.getMaxRows(), extra);
  sheet.getRange(1, 1, 1, headers.length).setValues([headers]).setFontWeight('bold').setBackground('#e8eaed').setWrap(true);
  sheet.setFrozenRows(1);
  if (rows.length) {
    Object.keys(formats).forEach(column => sheet.getRange(2, +column, rows.length, 1).setNumberFormat(formats[column]));
    sheet.getRange(2, 1, rows.length, headers.length).setValues(rows);
  }
  return sheet;
}

/** The report is formulas over the other tabs, so every number can be traced and settings apply at once. */
function writeReport_(book, count) {
  const rows = Array.from({ length: count }, (_, i) => reportRow_(i + 2));
  const sheet = writeTable_(book, 'Report', REPORT_HEADERS, rows,
    { 3: 'yyyy-mm-dd', 7: '0%', 8: '0%', 9: '0%', 10: '0%', 11: '0.0', 13: '0%' });
  sheet.setFrozenColumns(1);
  sheet.setColumnWidth(1, 320);
  sheet.setColumnWidth(14, 460);
  sheet.getRange(1, 1, count + 1, REPORT_HEADERS.length).setVerticalAlignment('top');
  if (count) { sheet.getRange(2, 1, count, 1).setWrap(true); sheet.getRange(2, 14, count, 1).setWrap(true); }
}

function reportRow_(r) {
  const id = `Videos!$A${r}`;
  return [
    `=Videos!B${r}`, `=Videos!C${r}`, `=Videos!D${r}`, `=Videos!E${r}`, `=Videos!F${r}`, `=Videos!G${r}`,
    `=IF(E${r}=0,"",F${r}/E${r})`,
    `=IF(E${r}=0,"",Videos!I${r})`,
    `=IFERROR(AVERAGEIFS(Videos!I$2:I,Videos!C$2:C,B${r},Videos!F$2:F,">0"),"")`,
    `=IFERROR(INDEX(FILTER(Retention!E$2:E,Retention!A$2:A=${id},Retention!D$2:D>=Settings!$B$5),1),"")`,
    `=IFERROR(INDEX(FILTER(Retention!D$2:D,Retention!A$2:A=${id},Retention!E$2:E<=0.5),1),"")`,
    `=SUMIFS(Traffic!D$2:D,Traffic!A$2:A,${id},Traffic!C$2:C,"SHORTS")`,
    `=IF(L${r}=0,"",SUMIFS(Traffic!E$2:E,Traffic!A$2:A,${id},Traffic!C$2:C,"SHORTS")/L${r})`,
    `=TEXTJOIN(". ",TRUE,` +
      `IF(F${r}<Settings!$B$8,"Small sample, treat as hints",""),` +
      `IF(J${r}="","No retention data yet",IF(J${r}<Settings!$B$6,"Weak opening: "&TEXT(J${r},"0%")&" left after "&Settings!$B$5&"s","")),` +
      `IF(K${r}="","","Half gone by "&TEXT(K${r},"0")&"s"),` +
      `IF(M${r}="","",IF(M${r}<Settings!$B$7,"Shorts feed: only "&TEXT(M${r},"0%")&" of views became engaged","")),` +
      `IF(OR(H${r}="",I${r}=""),"",IF(H${r}<I${r},"Watched less than your average "&LOWER(B${r}),"")))`,
  ];
}
