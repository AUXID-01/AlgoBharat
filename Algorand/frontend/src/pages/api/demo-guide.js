export default async function handler(req, res) {
  try {
    const response = await fetch("http://localhost:8000/demo-guide");
    const data = await response.json();
    res.status(200).json(data);
  } catch (err) {
    res.status(500).json({ error: "Failed to fetch demo guide" });
  }
}
