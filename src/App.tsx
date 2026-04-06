import { motion } from "framer-motion";
import { MessagePanel, ActionLog, ScreenPreview, SessionInfo, InputArea } from "./components/panels";
import { Zap } from "lucide-react";

function App() {
  return (
    <div className="h-screen w-screen flex flex-col bg-omni-bg overflow-hidden">
      {/* Header */}
      <motion.header
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="glass-strong border-b border-omni-elevated/30 px-6 py-3"
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 via-purple-500 to-pink-500 flex items-center justify-center shadow-lg shadow-purple-500/25">
              <Zap className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gradient">OmniControl</h1>
              <p className="text-xs text-omni-muted">AI Agent for Desktop</p>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-omni-elevated/30 border border-omni-elevated/20">
              <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span className="text-xs text-omni-muted">System Online</span>
            </div>
          </div>
        </div>
      </motion.header>

      {/* Main Content */}
      <main className="flex-1 grid grid-cols-12 gap-4 p-4 overflow-hidden">
        {/* Left Column - Messages & Actions */}
        <motion.div
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: 0.1 }}
          className="col-span-7 flex flex-col gap-4"
        >
          <div className="flex-1 min-h-0">
            <MessagePanel />
          </div>
          <div className="h-64">
            <ActionLog />
          </div>
        </motion.div>

        {/* Right Column - Screen & Session */}
        <motion.div
          initial={{ x: 20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="col-span-5 flex flex-col gap-4"
        >
          <div className="flex-1 min-h-0">
            <ScreenPreview />
          </div>
          <div className="h-64">
            <SessionInfo />
          </div>
        </motion.div>
      </main>

      {/* Input Area */}
      <motion.footer
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.3 }}
        className="px-4 pb-4"
      >
        <InputArea />
      </motion.footer>
    </div>
  );
}

export default App;
