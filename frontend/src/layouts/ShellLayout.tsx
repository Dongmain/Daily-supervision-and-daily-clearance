import { NavLink, Outlet } from "react-router-dom";

const navItems = [
  { to: "/", label: "首页" },
  { to: "/task-generation", label: "任务生成" },
  { to: "/report-verify", label: "复盘校验" },
  { to: "/scoreboard", label: "价值看板" },
];

export function ShellLayout() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">LangGraph + Python + React</p>
          <h1>“日盯日清”智能体平台 Demo</h1>
        </div>
        <nav className="topnav">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </header>
      <main className="page-wrap">
        <Outlet />
      </main>
    </div>
  );
}

