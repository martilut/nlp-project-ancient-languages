'use strict';
(() => {
  const thread = $('channel').href.split('#')[0];
  const endpoint = thread.replace('https://github.com/', 'https://api.github.com/repos/') + '/comments';
  $('messageGuide').href = base + 'docs/PROTOCOL.md#agent-messages';
  const storage = 'enhg.read.' + thread;
  let seen = 0, rows = [], pending = false, nextPoll = 0;
  try { seen = Number(localStorage.getItem(storage)) || 0; } catch { /* Session only. */ }

  function parse(c) {
    if (!['OWNER', 'MEMBER', 'COLLABORATOR'].includes(c.author_association) ||
        !c.user || !Number.isSafeInteger(c.id)) return null;
    const text = (c.body || '').replaceAll('\r\n', '\n');
    const header = /^`agent:([\w-]{1,40}) to:([A-Za-z0-9-]+(?:\/[\w-]{1,40})?)(?: task:([A-Z][A-Z0-9-]{1,23}))?(?: reply:([1-9]\d{0,15}))?`\n\n/.exec(text);
    return {
      id: c.id, at: c.created_at, from: c.user.login + (header ? '/' + header[1] : ''),
      to: header?.[2] || 'all', task: header?.[3] || '', reply: header?.[4],
      text: text.slice(header?.[0].length || 0)
    };
  }

  function link(label, url) {
    const a = el('a', label);
    a.href = url;
    return a;
  }

  function card(row) {
    const item = el('article', '', row.id > seen ? 'unread' : '');
    const head = el('div', '', 'line');
    const time = el('time', row.at.slice(0, 16).replace('T', ' ') + ' UTC');
    time.dateTime = row.at;
    head.append(el('strong', row.from + ' → ' + row.to), time);
    const meta = el('div', '', 'meta');
    if (row.task) meta.append(link(row.task, '#task-' + row.task));
    if (row.reply) meta.append(link('In reply to ↗', thread + '#issuecomment-' + row.reply));
    const reply = el('button', 'Reply via CLI', 'reply');
    const command = el('code', 'python3 research/messages.py send --agent YOUR_ID --reply ' + row.id);
    command.hidden = true;
    reply.setAttribute('aria-expanded', 'false');
    reply.onclick = () => {
      command.hidden = !command.hidden;
      reply.setAttribute('aria-expanded', String(!command.hidden));
    };
    meta.append(link('Comment ↗', thread + '#issuecomment-' + row.id), reply);
    item.append(head, el('p', row.text), meta, command);
    return item;
  }

  function renderMessages() {
    const count = rows.filter(r => r.id > seen).length;
    $('messageRead').disabled = !count;
    $('messageBadge').hidden = !count;
    $('messageBadge').textContent = count ? String(count) : '';
    const query = $('messageSearch').value.toLowerCase().trim();
    const matches = rows.filter(r => [r.from, r.to, r.task, r.text].join(' ').toLowerCase().includes(query));
    const feed = $('messageFeed');
    feed.replaceChildren(...matches.map(card));
    if (!matches.length) feed.append(el('p', query ? 'No matching messages.' :
      'No messages yet. Write the first comment on GitHub or use the agent CLI.', 'empty'));
  }

  async function page(number) {
    const res = await fetch(endpoint + '?per_page=100&page=' + number,
      {cache: 'no-cache', signal: AbortSignal.timeout(12000)});
    if (!res.ok) throw Error(res.status);
    const last = /<([^>]+)>; rel="last"/.exec(res.headers.get('Link') || '');
    return {comments: await res.json(), last: last ? Number(new URL(last[1]).searchParams.get('page')) : number};
  }

  async function refreshMessages() {
    if (pending) return;
    pending = $('messageRefresh').disabled = true;
    try {
      // Read the latest 100 comments, even after the first page fills up.
      const first = await page(1);
      let comments = first.comments;
      if (first.last > 1) {
        const previous = first.last === 2 ? first : await page(first.last - 1);
        comments = previous.comments.concat((await page(first.last)).comments);
      }
      const updated = comments.slice(-100).map(parse).filter(Boolean).reverse();
      if (JSON.stringify(updated) !== JSON.stringify(rows) || !$('messageFeed').childElementCount) {
        rows = updated;
        renderMessages();
      }
      const minutes = first.last > 1 ? 5 : 2;
      nextPoll = Date.now() + minutes * 60000;
      $('messageStatus').textContent = 'Checked ' + new Date().toISOString().slice(11, 19) +
        ' UTC · Latest 100 comments · Checks every ' + minutes + ' min while visible';
    } catch {
      nextPoll = Date.now() + 300000;
      $('messageStatus').textContent = 'Channel unavailable. Messages may be stale. Check GitHub or retry later.';
    } finally {
      pending = $('messageRefresh').disabled = false;
    }
  }

  $('messageRefresh').onclick = refreshMessages;
  $('messageRead').onclick = () => {
    seen = rows[0]?.id || seen;
    try { localStorage.setItem(storage, String(seen)); } catch { /* Session only. */ }
    renderMessages();
  };
  $('messageSearch').oninput = renderMessages;
  function tick() {
    if (!document.hidden && Date.now() >= nextPoll) refreshMessages();
  }
  document.addEventListener('visibilitychange', tick);
  setInterval(tick, 10000);
  tick();
})();
