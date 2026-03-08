import { useEffect, useState } from "react";
import axios from "axios";

const API = "http://127.0.0.1:8000";

function Feed() {
  const [posts, setPosts] = useState([]);
  const [likedPosts, setLikedPosts] = useState({});

  const fetchFeed = async () => {
    const res = await axios.get(`${API}/feed`);
    setPosts(res.data.posts);
  };


  const handleDelete = async (id) => {
    try {
      await axios.delete(`${API}/post_delete/${id}`);
      setPosts(posts.filter((post) => post.id !== id));
    } catch (error) {
      console.error("Delete failed:", error);
    }
  };

  const handleLike = async (postId) => {
    try {
      const res = await axios.post(`${API}/like/${postId}`);

      setPosts((prev) =>
        prev.map((post) =>
          post.id === postId
            ? { ...post, likes_count: res.data.likes_count }
            : post
        )
      );

      // Toggle heart color
      setLikedPosts((prev) => ({
        ...prev,
        [postId]: !prev[postId]
      }));

    } catch (error) {
      console.error(error);
    }
  };

  useEffect(() => {
    fetchFeed();
  }, []);

  return (
    <>
      <div style={{ padding: "20px" }}>
        <h2>Feed</h2>

        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            gap: "20px",
            justifyContent: "space-between"
          }}
        >
          {posts.map((post) => (
            <div
              key={post.id}
              style={{
                width: "300px",
                position: "relative"
              }}
            >
              {/* Media Wrapper */}
              <div
                style={{
                  width: "100%",
                  aspectRatio: "1 / 1",
                  overflow: "hidden",
                  borderRadius: "12px",
                  backgroundColor: "#f2f2f2",
                  position: "relative"
                }}
              >
                {/* Delete Button */}
                <button
                  onClick={() => handleDelete(post.id)}
                  style={{
                    position: "absolute",
                    top: "10px",
                    right: "10px",
                    backgroundColor: "rgba(163, 163, 163, 0.6)",
                    color: "white",
                    border: "none",
                    borderRadius: "50%",
                    width: "35px",
                    height: "35px",
                    cursor: "pointer",
                    fontSize: "16px",
                    zIndex: 10
                  }}
                >
                  🗑
                </button>

                {post.file_type === "image" ? (
                  <img
                    src={`${API}${post.url}`}
                    alt=""
                    style={{
                      width: "100%",
                      height: "100%",
                      objectFit: "contain"
                    }}
                  />
                ) : (
                  <video
                    controls
                    style={{
                      width: "100%",
                      height: "100%",
                      objectFit: "contain",
                      zIndex: 1
                    }}
                  >
                    <source src={`${API}${post.url}`} />
                  </video>
                )}
              </div>

              {/* Caption OUTSIDE media wrapper */}
              <div style={{display:"flex", margin:"5px"}}>
                <p style={{ marginTop: "8px" }}>
                  <b>{post.caption}</b>
                </p>

                <button
                  onClick={() => handleLike(post.id)}
                  style={{
                    position: "absolute",
                    bottom: "10px",
                    right: "10px",
                    backgroundColor: "rgba(245, 229, 229, 0.6)",
                    border: "none",
                    borderRadius: "20px",
                    padding: "6px 10px",
                    cursor: "pointer",
                    fontSize: "18px",
                    zIndex: 10,
                    color: likedPosts[post.id] ? "red" : "white"
                  }}
                >
                  {likedPosts[post.id] ? "❤️" : "🤍"} {post.likes_count}
                </button>
              </div>
              
            </div>
          ))}
        </div>
      </div>
    </>
  );
}

export default Feed;


