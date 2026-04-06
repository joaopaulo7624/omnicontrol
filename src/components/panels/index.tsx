import { AnimatePresence, motion } from "framer-motion";
import { Button } from "./ui/button";
import { Input } from "./ui/input";
import { ScrollArea } from "./ui/scroll-area";
import { Badge } from "./ui/badge";
import { Card } from "./ui/card";
import { useOmniStore } from "../store/omniStore";
import {
  Send,
  Mic,
  Square,
  Loader2,
  MessageSquare,
  Activity,
  Monitor,
  Settings,
  Zap,
  CheckCircle2,
  XCircle,
  Clock,
} from "lucide-react";
import { useState } from "react";

export function MessagePanel() {
  const { messages, session, isLoading } = useOmniStore();
  const scrollRef = useState<HTMLDivElement | null>(null);

  return (
    <Card className="flex flex-col h-full border-omni-elevated/30">
      <div className="flex items-center justify-between px-4 py-3 border-b border-omni-elevated/30">
        <div className="flex items-center gap-2">
          <MessageSquare className="w-4 h-4 text-omni-accent" />
          <h3 className="text-sm font-semibold text-omni-text">Agent Output</h3>
        </div>
        {session.status === "running" && (
          <Badge variant="default" className="text-xs">
            <Loader2 className="w-3 h-3 mr-1 animate-spin" />
            Running
          </Badge>
        )}
        {session.status === "idle" && (
          <Badge variant="secondary" className="text-xs">
            Idle
          </Badge>
        )}
      </div>

      <ScrollArea className="flex-1 p-4">
        <div className="space-y-4">
          <AnimatePresence mode="popLayout">
            {messages.length === 0 && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="flex flex-col items-center justify-center py-12 text-center"
              >
                <div className="w-16 h-16 rounded-full bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center mb-4">
                  <Zap className="w-8 h-8 text-white" />
                </div>
                <h4 className="text-lg font-semibold text-omni-text mb-2">
                  OmniControl Ready
                </h4>
                <p className="text-sm text-omni-muted max-w-xs">
                  Send a command to the AI agent. It can see your screen, plan
                  actions, and execute them safely.
                </p>
              </motion.div>
            )}

            {messages.map((message) => (
              <motion.div
                key={message.id}
                layout
                initial={{ opacity: 0, y: 20, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                transition={{ duration: 0.2 }}
                className={`flex ${
                  message.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`max-w-[85%] rounded-2xl px-4 py-3 ${
                    message.role === "user"
                      ? "bg-omni-accent text-white rounded-br-md"
                      : message.role === "system"
                      ? "bg-omni-elevated/50 text-omni-muted border border-omni-elevated/30"
                      : "bg-omni-surface border border-omni-elevated/30 text-omni-text rounded-bl-md"
                  }`}
                >
                  {message.role === "system" && (
                    <div className="flex items-center gap-2 mb-1">
                      <Activity className="w-3 h-3" />
                      <span className="text-xs font-medium">System</span>
                    </div>
                  )}
                  <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                  <div
                    className={`flex items-center justify-end mt-2 text-xs ${
                      message.role === "user"
                        ? "text-white/70"
                        : "text-omni-muted"
                    }`}
                  >
                    <Clock className="w-3 h-3 mr-1" />
                    {message.timestamp.toLocaleTimeString()}
                  </div>
                </div>
              </motion.div>
            ))}

            {isLoading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex items-center gap-2 text-omni-muted text-sm"
              >
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Agent is thinking...</span>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
        <div ref={scrollRef} />
      </ScrollArea>
    </Card>
  );
}

export function ActionLog() {
  const { actions } = useOmniStore();

  return (
    <Card className="flex flex-col h-full border-omni-elevated/30">
      <div className="flex items-center justify-between px-4 py-3 border-b border-omni-elevated/30">
        <div className="flex items-center gap-2">
          <Activity className="w-4 h-4 text-omni-accent" />
          <h3 className="text-sm font-semibold text-omni-text">Action Log</h3>
        </div>
        <Badge variant="secondary" className="text-xs">
          {actions.length} actions
        </Badge>
      </div>

      <ScrollArea className="flex-1 p-4">
        <div className="space-y-2">
          <AnimatePresence mode="popLayout">
            {actions.length === 0 && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="text-center py-8 text-omni-muted text-sm"
              >
                No actions executed yet
              </motion.div>
            )}

            {actions.map((action) => (
              <motion.div
                key={action.id}
                layout
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className="flex items-start gap-3 p-3 rounded-lg bg-omni-elevated/30 border border-omni-elevated/20"
              >
                <div className="mt-0.5">
                  {action.status === "success" && (
                    <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  )}
                  {action.status === "error" && (
                    <XCircle className="w-4 h-4 text-red-400" />
                  )}
                  {(action.status === "pending" || action.status === "executing") && (
                    <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />
                  )}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium text-omni-text capitalize">
                      {action.type.replace("_", " ")}
                    </span>
                    <Badge
                      variant={
                        action.severity === "dangerous"
                          ? "destructive"
                          : action.severity === "caution"
                          ? "warning"
                          : "secondary"
                      }
                      className="text-[10px]"
                    >
                      {action.severity}
                    </Badge>
                  </div>
                  {action.reasoning && (
                    <p className="text-xs text-omni-muted mt-1 truncate">
                      {action.reasoning}
                    </p>
                  )}
                </div>

                {action.confidence > 0 && (
                  <div className="text-xs text-omni-muted">
                    {Math.round(action.confidence * 100)}%
                  </div>
                )}
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      </ScrollArea>
    </Card>
  );
}

export function ScreenPreview() {
  const { screenCaptures } = useOmniStore();
  const latestCapture = screenCaptures[screenCaptures.length - 1];

  return (
    <Card className="flex flex-col h-full border-omni-elevated/30">
      <div className="flex items-center justify-between px-4 py-3 border-b border-omni-elevated/30">
        <div className="flex items-center gap-2">
          <Monitor className="w-4 h-4 text-omni-accent" />
          <h3 className="text-sm font-semibold text-omni-text">Screen Preview</h3>
        </div>
      </div>

      <div className="flex-1 flex items-center justify-center p-4 bg-omni-bg/50">
        {latestCapture ? (
          <motion.img
            key={latestCapture.id}
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            src={`data:image/png;base64,${latestCapture.data}`}
            alt="Screen capture"
            className="max-w-full max-h-full rounded-lg border border-omni-elevated/50"
          />
        ) : (
          <div className="text-center">
            <Monitor className="w-12 h-12 text-omni-muted/30 mx-auto mb-3" />
            <p className="text-sm text-omni-muted">No screen capture yet</p>
          </div>
        )}
      </div>
    </Card>
  );
}

export function SessionInfo() {
  const { session } = useOmniStore();

  const formatDuration = (ms?: number) => {
    if (!ms) return "0s";
    const seconds = Math.floor(ms / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);

    if (hours > 0) return `${hours}h ${minutes % 60}m`;
    if (minutes > 0) return `${minutes}m ${seconds % 60}s`;
    return `${seconds}s`;
  };

  const successRate =
    session.totalActions > 0
      ? Math.round((session.successfulActions / session.totalActions) * 100)
      : 0;

  return (
    <Card className="flex flex-col h-full border-omni-elevated/30">
      <div className="flex items-center justify-between px-4 py-3 border-b border-omni-elevated/30">
        <div className="flex items-center gap-2">
          <Settings className="w-4 h-4 text-omni-accent" />
          <h3 className="text-sm font-semibold text-omni-text">Session Info</h3>
        </div>
      </div>

      <ScrollArea className="flex-1 p-4">
        <div className="space-y-4">
          <div>
            <div className="text-xs text-omni-muted mb-1">Status</div>
            <Badge
              variant={
                session.status === "running"
                  ? "default"
                  : session.status === "error"
                  ? "destructive"
                  : "secondary"
              }
              className="capitalize"
            >
              {session.status}
            </Badge>
          </div>

          {session.currentTask && (
            <div>
              <div className="text-xs text-omni-muted mb-1">Current Task</div>
              <p className="text-sm text-omni-text">{session.currentTask}</p>
            </div>
          )}

          <div>
            <div className="text-xs text-omni-muted mb-1">Progress</div>
            <div className="flex items-center gap-2">
              <div className="flex-1 text-xs text-omni-text">
                Step {session.currentStep || 0} / {session.plan?.length || 0}
              </div>
            </div>
          </div>

          <div className="pt-2 border-t border-omni-elevated/30">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <div className="text-xs text-omni-muted">Total Actions</div>
                <div className="text-lg font-bold text-omni-text">
                  {session.totalActions}
                </div>
              </div>
              <div>
                <div className="text-xs text-omni-muted">Success Rate</div>
                <div className="text-lg font-bold text-emerald-400">
                  {successRate}%
                </div>
              </div>
              <div>
                <div className="text-xs text-omni-muted">Successful</div>
                <div className="text-sm font-semibold text-emerald-400">
                  {session.successfulActions}
                </div>
              </div>
              <div>
                <div className="text-xs text-omni-muted">Failed</div>
                <div className="text-sm font-semibold text-red-400">
                  {session.failedActions}
                </div>
              </div>
            </div>
          </div>

          <div className="pt-2 border-t border-omni-elevated/30">
            <div className="text-xs text-omni-muted">Duration</div>
            <div className="text-sm font-mono text-omni-text">
              {formatDuration(session.duration)}
            </div>
          </div>
        </div>
      </ScrollArea>
    </Card>
  );
}

export function InputArea() {
  const [input, setInput] = useState("");
  const { isLoading, session, setSession, setLoading, addMessage } = useOmniStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    // Add user message
    addMessage({
      role: "user",
      content: input.trim(),
    });

    // Update session
    setSession({
      status: "running",
      currentTask: input.trim(),
      startedAt: new Date(),
    });

    setLoading(true);
    setInput("");

    // TODO: Call Tauri backend to execute agent
    // For now, simulate response
    setTimeout(() => {
      addMessage({
        role: "agent",
        content: "Command received. Processing...",
      });
      setLoading(false);
      setSession({ status: "idle" });
    }, 2000);
  };

  const handleStop = () => {
    setSession({ status: "idle" });
    setLoading(false);
    addMessage({
      role: "system",
      content: "Agent stopped by user.",
    });
  };

  return (
    <div className="glass-strong rounded-xl p-3">
      <form onSubmit={handleSubmit} className="flex items-center gap-2">
        <Button
          type="button"
          variant="ghost"
          size="icon"
          className="shrink-0"
          disabled={isLoading}
        >
          <Mic className="w-5 h-5" />
        </Button>

        <Input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your command..."
          className="flex-1 bg-transparent border-0 focus-visible:ring-0 px-3 py-2 h-10"
          disabled={isLoading}
        />

        {isLoading ? (
          <Button
            type="button"
            variant="destructive"
            size="icon"
            onClick={handleStop}
            className="shrink-0"
          >
            <Square className="w-4 h-4" />
          </Button>
        ) : (
          <Button
            type="submit"
            variant="gradient"
            size="icon"
            disabled={!input.trim()}
            className="shrink-0"
          >
            <Send className="w-4 h-4" />
          </Button>
        )}
      </form>
    </div>
  );
}
