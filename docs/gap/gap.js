// Prompts are visible and selectable even when clipboard access is unavailable.
for (const button of document.querySelectorAll('button[data-copy]')) {
  const field = document.getElementById(button.dataset.copy)
  const status = document.getElementById(field.id + '-status')
  const he = document.documentElement.lang === 'he'
  button.hidden = false
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(field.value)
      status.textContent = he ? 'הועתק. אפשר להדביק בצ׳אט עם הסוכן שלך.' : 'Copied. Paste into your coding agent.'
      window.bizCount?.(field.id)
    } catch {
      field.focus()
      field.select()
      status.textContent = he ? 'הטקסט מסומן. אפשר להעתיק ידנית.' : 'Text selected. Copy it manually.'
    }
  })
}
