function App() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col items-center justify-center p-4">
      <div className="max-w-md w-full bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-2xl space-y-4">
        <h1 className="text-2xl font-bold text-violet-400">Agent-OS Web Studio</h1>
        <p className="text-slate-400 text-sm">
          Локальный шаблон интерфейса готов для работы с Dyad. Измените этот файл или добавьте новые компоненты.
        </p>
        <div className="pt-4 border-t border-slate-800 flex justify-between items-center text-xs text-slate-500">
          <span>Версия: 1.0.0</span>
          <span>Статус: Готов</span>
        </div>
      </div>
    </div>
  );
}

export default App;
