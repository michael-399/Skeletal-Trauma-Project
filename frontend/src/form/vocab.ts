import type { Vocabularies, VocabularyOption } from '../api/userCases';

export function optionsFor(vocabs: Vocabularies, name: string | undefined): VocabularyOption[] {
  return name ? vocabs.vocabularies[name] ?? [] : [];
}

/** Display label for a stored value ("NR" -> "Not reported"). */
export function labelFor(vocabs: Vocabularies, vocab: string | undefined, value: string): string {
  return optionsFor(vocabs, vocab).find((o) => o.value === value)?.name ?? value;
}
