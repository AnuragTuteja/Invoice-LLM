import React, { useState } from "react";
import axios from "axios";

function App() {
  const [file, setFile] = useState(null);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) return alert("Select a file first");
    if (!username || !password) return alert("Enter username and password");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await axios.post(
        "http://127.0.0.1:8000/api/invoices/",
        formData,
        {
          auth: {
            username: username,
            password: password,
          },
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );
      setData(response.data.parsed_json);
      setError("");
    } catch (err) {
      console.error(err);
      setError("Error uploading file or authenticating. Check username/password.");
      setData(null);
    }
  };

  return (
    <div style={{ padding: "20px", fontFamily: "Arial", maxWidth: "600px", margin: "auto" }}>
      <h2>Invoice Uploader</h2>

      <div style={{ marginBottom: "10px" }}>
        <label>Username: </label>
        <input
          type="text"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          style={{ marginRight: "10px" }}
        />
        <label>Password: </label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
      </div>

      <div style={{ marginBottom: "10px" }}>
        <input type="file" onChange={handleFileChange} />
        <button onClick={handleUpload} style={{ marginLeft: "10px" }}>
          Upload
        </button>
      </div>

      {error && <p style={{ color: "red" }}>{error}</p>}

      {data && (
        <div style={{ marginTop: "20px", border: "1px solid #ccc", padding: "15px", borderRadius: "8px" }}>
          <h3>Invoice Details</h3>
          <p><strong>Invoice Date:</strong> {data.invoice_date || "Not found"}</p>
          <p><strong>Invoice Number:</strong> {data.invoice_number || "Not found"}</p>
          <p><strong>Amount:</strong> {data.amount || "Not found"}</p>
          <p><strong>Due Date:</strong> {data.due_date || "Not found"}</p>
        </div>
      )}
    </div>
  );
}

export default App;
