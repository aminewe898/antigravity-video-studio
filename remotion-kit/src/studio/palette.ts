export interface WarmPalette {
  charcoal: string;
  espresso: string;
  paper: string;
  warmGray: string;
  mutedInk: string;
  tungsten: string;
  ochre: string;
  sage: string;
}

export const HUMAN_PALETTES: Record<string, WarmPalette> = {
  kodak_archive: {
    charcoal: '#161311',
    espresso: '#211C18',
    paper: '#F1E9DC',
    warmGray: '#DFD6C7',
    mutedInk: '#6E6459',
    tungsten: '#D96B27',
    ochre: '#C8923A',
    sage: '#4F6A52',
  },
  darkroom_warm: {
    charcoal: '#13110F',
    espresso: '#1E1A16',
    paper: '#EFE7DA',
    warmGray: '#D8CEBE',
    mutedInk: '#8A7F72',
    tungsten: '#E07A38',
    ochre: '#D1A054',
    sage: '#5E7A61',
  },
};

export const IG_REEL_SAFE = {
  top: 190,
  bottom: 310,
  left: 64,
  right: 145,
};

export const YOUTUBE_SAFE = {
  top: 64,
  bottom: 72,
  left: 96,
  right: 96,
};

export const ORGANIC_SPRING = {
  damping: 18,
  stiffness: 95,
  mass: 0.9,
};

export const DOPAMINE_SPRING = {
  damping: 14,
  stiffness: 180,
  mass: 0.65,
};
