// Prompts are visible and selectable even when clipboard access is unavailable.
// Copying happens only on a click. Nothing is opened or sent from here.
const he = document.documentElement.lang === 'he'
const done = {
  opener: he ? 'הועתק. פותחים את מסנג׳ר, מדביקים, בודקים ושולחים בעצמכם.' : 'Copied. Open Messenger, paste it, review it and send it yourself.'
}
// The opener reuses the allowlisted invite counter, which the GAP pages did not use before.
const counts = {opener: 'invite'}
for (const button of document.querySelectorAll('button[data-copy]')) {
  const field = document.getElementById(button.dataset.copy)
  const status = document.getElementById(field.id + '-status')
  button.hidden = false
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(field.value)
      status.textContent = done[field.id] || (he ? 'הועתק. אפשר להדביק בצ׳אט עם הסוכן שלך.' : 'Copied. Paste into your coding agent.')
      window.bizCount?.(counts[field.id] || field.id)
    } catch {
      field.focus()
      field.select()
      status.textContent = he ? 'הטקסט מסומן. אפשר להעתיק ידנית.' : 'Text selected. Copy it manually.'
    }
  })
}
