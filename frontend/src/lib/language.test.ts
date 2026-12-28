import { describe, expect, it } from 'vitest';
import { replyIn, replyLanguage } from './language';

describe('French response rules', () => {
  it('always asks for French France', () => {
    expect(replyLanguage('fr-FR')).toContain('français de France');
    expect(replyLanguage('fr-FR', true)).toContain('français de France');
  });
  it('keeps the last French request in context', () => {
    expect(replyIn('Quel temps fait-il aujourd’hui ?', 'fr-FR')).toContain('français');
  });
  it('does not add a language hint for an empty utterance', () => {
    expect(replyIn('12', 'fr-FR')).toBe('');
    expect(replyIn('', 'fr-FR')).toBe('');
  });
  it('does not expose legacy languages', () => {
    expect(replyLanguage('en-IN')).toContain('français');
    expect(replyLanguage('hi-IN')).toContain('français');
  });
});
