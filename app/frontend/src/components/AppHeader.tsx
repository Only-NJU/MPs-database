import { NavLink } from "react-router-dom";

const links: { to: string; label: string; end?: boolean }[] = [
  { to: "/", label: "首页", end: true },
  { to: "/upload", label: "原始数据上传" },
  { to: "/dataset", label: "数据集与统计" },
  { to: "/guides", label: "检测指南" },
];

export function AppHeader() {
  return (
    <header className="nav">
      <NavLink to="/" className="brand" end>
        微塑料检测平台
      </NavLink>
      <nav className="links" aria-label="主导航">
        {links.map(({ to, label, end }) => (
          <NavLink
            key={to}
            to={to}
            end={Boolean(end)}
            className={({ isActive }) => "nav-link" + (isActive ? " nav-link--active" : "")}
          >
            {label}
          </NavLink>
        ))}
      </nav>
    </header>
  );
}
