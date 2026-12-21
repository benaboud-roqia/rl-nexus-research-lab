import { create } from 'zustand'
import type { Lang, Theme } from './types'

type Profile = {
  github: string
  linkedin: string
  kaggle: string
}

type State = {
  theme: Theme
  lang: Lang
  backendOnline: boolean
  profile: Profile
  setTheme: (theme: Theme) => void
  setLang: (lang: Lang) => void
  setBackendOnline: (online: boolean) => void
  setProfile: (profile: Profile) => void
}

const stored = (key: string, fallback: string) =>
  typeof localStorage === 'undefined' ? fallback : localStorage.getItem(key) ?? fallback

export const useLab = create<State>((set) => ({
  theme: (stored('nexus-theme', 'dark') as Theme) || 'dark',
  lang: (stored('nexus-lang', 'en') as Lang) || 'en',
  backendOnline: false,
  profile: {
    github: stored('nexus-github', ''),
    linkedin: stored('nexus-linkedin', ''),
    kaggle: stored('nexus-kaggle', ''),
  },
  setTheme: (theme) => {
    localStorage.setItem('nexus-theme', theme)
    document.documentElement.classList.toggle('light', theme === 'light')
    set({ theme })
  },
  setLang: (lang) => {
    localStorage.setItem('nexus-lang', lang)
    set({ lang })
  },
  setBackendOnline: (backendOnline) => set({ backendOnline }),
  setProfile: (profile) => {
    localStorage.setItem('nexus-github', profile.github)
    localStorage.setItem('nexus-linkedin', profile.linkedin)
    localStorage.setItem('nexus-kaggle', profile.kaggle)
    set({ profile })
  },
}))
