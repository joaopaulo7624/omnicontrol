import { create } from "zustand";
import { immer } from "zustand/middleware/immer";
import type {
  Message,
  Action,
  SessionInfo,
  ScreenCapture,
  VoiceState,
  ProviderConfig,
} from "../types";

interface OmniStore {
  // Session
  session: SessionInfo;
  setSession: (session: Partial<SessionInfo>) => void;

  // Messages
  messages: Message[];
  addMessage: (message: Omit<Message, "id" | "timestamp">) => void;
  updateMessage: (id: string, updates: Partial<Message>) => void;

  // Actions
  actions: Action[];
  addAction: (action: Omit<Action, "id" | "timestamp">) => void;
  updateAction: (id: string, updates: Partial<Action>) => void;

  // Screen Captures
  screenCaptures: ScreenCapture[];
  addScreenCapture: (capture: Omit<ScreenCapture, "id">) => void;
  clearScreenCaptures: () => void;

  // Voice
  voice: VoiceState;
  setVoiceState: (state: Partial<VoiceState>) => void;

  // Config
  config: ProviderConfig;
  setConfig: (config: Partial<ProviderConfig>) => void;

  // Loading
  isLoading: boolean;
  setLoading: (loading: boolean) => void;

  // Error
  error?: string;
  setError: (error?: string) => void;

  // Reset
  resetSession: () => void;
}

const defaultConfig: ProviderConfig = {
  vision: {
    provider: "ollama",
    model: "llava:latest",
  },
  ocr: {
    provider: "easyocr",
    useGpu: false,
  },
  voice: {
    sttModel: "base",
    ttsProvider: "pyttsx3",
  },
  agent: {
    maxSteps: 20,
    temperature: 0.7,
    requireConfirmation: true,
  },
};

const defaultSession: SessionInfo = {
  status: "idle",
  totalActions: 0,
  successfulActions: 0,
  failedActions: 0,
};

const defaultVoice: VoiceState = {
  isListening: false,
  isSpeaking: false,
};

export const useOmniStore = create<OmniStore>()(
  immer((set) => ({
    // Initial state
    session: defaultSession,
    messages: [],
    actions: [],
    screenCaptures: [],
    voice: defaultVoice,
    config: defaultConfig,
    isLoading: false,

    // Session
    setSession: (updates) => {
      set((state) => {
        Object.assign(state.session, updates);
      });
    },

    // Messages
    addMessage: (message) => {
      set((state) => {
        state.messages.push({
          ...message,
          id: crypto.randomUUID(),
          timestamp: new Date(),
        });
      });
    },
    updateMessage: (id, updates) => {
      set((state) => {
        const msg = state.messages.find((m) => m.id === id);
        if (msg) Object.assign(msg, updates);
      });
    },

    // Actions
    addAction: (action) => {
      set((state) => {
        state.actions.push({
          ...action,
          id: crypto.randomUUID(),
          timestamp: new Date(),
        });
        state.session.totalActions += 1;
        if (action.status === "success") state.session.successfulActions += 1;
        if (action.status === "error") state.session.failedActions += 1;
      });
    },
    updateAction: (id, updates) => {
      set((state) => {
        const action = state.actions.find((a) => a.id === id);
        if (action) {
          const oldStatus = action.status;
          Object.assign(action, updates);
          if (updates.status && updates.status !== oldStatus) {
            if (updates.status === "success") state.session.successfulActions += 1;
            if (updates.status === "error") state.session.failedActions += 1;
          }
        }
      });
    },

    // Screen Captures
    addScreenCapture: (capture) => {
      set((state) => {
        state.screenCaptures.push({
          ...capture,
          id: crypto.randomUUID(),
        });
      });
    },
    clearScreenCaptures: () => {
      set((state) => {
        state.screenCaptures = [];
      });
    },

    // Voice
    setVoiceState: (updates) => {
      set((state) => {
        Object.assign(state.voice, updates);
      });
    },

    // Config
    setConfig: (updates) => {
      set((state) => {
        state.config = { ...state.config, ...updates };
      });
    },

    // Loading
    setLoading: (loading) => {
      set((state) => {
        state.isLoading = loading;
      });
    },

    // Error
    setError: (error) => {
      set((state) => {
        state.error = error;
      });
    },

    // Reset
    resetSession: () => {
      set((state) => {
        state.session = { ...defaultSession, startedAt: new Date() };
        state.messages = [];
        state.actions = [];
        state.screenCaptures = [];
        state.error = undefined;
        state.isLoading = false;
      });
    },
  }))
);
