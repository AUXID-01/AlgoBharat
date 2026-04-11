import { NextResponse } from 'next/server';

export async function GET() {
  try {
    const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "https://algobharat-1.onrender.com";
    const endpoint = `${BASE_URL}/demo-guide`;
    console.log("Calling API:", endpoint);
    
    const response = await fetch(endpoint);
    const data = await response.json();
    
    return NextResponse.json(data);
  } catch (err) {
    return NextResponse.json({ error: "Failed to fetch demo guide" }, { status: 500 });
  }
}
