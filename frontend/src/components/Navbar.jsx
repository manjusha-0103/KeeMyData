import { Link } from "react-router-dom";

function Navbar() {
  return (
    <nav style={{ padding: "15px", background: "#222" }}>
      <Link to="/" style={{ color: "white", marginRight: "20px" }}>
        Feed
      </Link>
      <Link to="/upload" style={{ color: "white" }}>
        Add Post
      </Link>

    </nav>
  );
}

export default Navbar;