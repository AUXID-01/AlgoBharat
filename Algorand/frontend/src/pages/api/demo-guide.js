export default async function handler(req, res) {
  try {
    const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "https://algobharat-1.onrender.com";
    const endpoint = `${BASE_URL}/demo-guide`;
    console.log("Calling API:", endpoint);
    const response = await fetch(endpoint);
    const data = await response.json();
    res.status(200).json(data);
  } catch (err) {
    res.status(500).json({ error: "Failed to fetch demo guide" });
  }
}
