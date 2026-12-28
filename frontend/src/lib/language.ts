/** The application exposes French (France) as its only user-selectable language. */
export function replyLanguage(_lang: string, brief = false): string {
  return brief
    ? 'Réponds toujours en français de France, avec des phrases courtes et naturelles.'
    : 'Réponds toujours en français de France, quelle que soit la langue de la demande. Utilise un français naturel et conserve les termes techniques nécessaires.';
}

/** Keep the selected French response language while incorporating the latest request. */
export function replyIn(said: string, _lang: string): string {
  const words = said.match(/[\p{L}\p{M}]+/gu) ?? [];
  return words.length ? ' Réponds en français de France, en tenant compte du dernier message de l’utilisateur.' : '';
}
