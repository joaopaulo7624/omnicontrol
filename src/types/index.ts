// Types for OmniControl

export type ActionSeverity = "safe" | "caution" | "dangerous";
export type ActionType =
  | "click"
  | "double_click"
  | "right_click"
  | "type_text"
  | "paste_text"
  | "hotkey"
  | "press_key"
  | "scroll"
  | "drag"
  | "move_mouse"
  | "wait"
  | "screenshot"
  | "copy"
  | "select_all"
  | "open_app"
  | "done"
  | "search_memory";

export interface Action {
  id: string;
  type: ActionType;
  severity: ActionSeverity;
  parameters: Record<string, unknown>;
  reasoning?: string;
  confidence: number;
  status: "pending" | "executing" | "success" | "error" | "cancelled";
  timestamp: Date;
  duration?: number;
  error?: string;
}

export interface Message {
  id: string;
  role: "user" | "agent" | "system";
  content: string;
  timestamp: Date;
  actions?: Action[];
  metadata?: Record<string, unknown>;
}

export interface SessionInfo {
  status: "idle" | "running" | "paused" | "error";
  currentTask?: string;
  plan?: string[];
  currentStep?: number;
  totalActions: number;
  successfulActions: number;
  failedActions: number;
  startedAt?: Date;
  duration?: number;
}

export interface ScreenCapture {
  id: string;
  data: string; // base64
  timestamp: Date;
  width: number;
  height: number;
}

export interface VoiceState {
  isListening: boolean;
  isSpeaking: boolean;
  transcription?: string;
  error?: string;
}

export interface ProviderConfig {
  vision: {
    provider: "ollama" | "openai" | "anthropic" | "google";
    model: string;
    apiKey?: string;
  };
  ocr: {
    provider: "easyocr" | "tesseract";
    useGpu: boolean;
  };
  voice: {
    sttModel: string;
    ttsProvider: "pyttsx3" | "coqui" | "elevenlabs";
    elevenLabsApiKey?: string;
  };
  agent: {
    maxSteps: number;
    temperature: number;
    requireConfirmation: boolean;
  };
}

export interface AppState {
  session: SessionInfo;
  messages: Message[];
  actions: Action[];
  screenCaptures: ScreenCapture[];
  voice: VoiceState;
  config: ProviderConfig;
  isLoading: boolean;
  error?: string;
}
