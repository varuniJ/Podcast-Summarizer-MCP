# podcast_mcp_server.py
from mcp.server.fastmcp import FastMCP
from groq import Groq
from faster_whisper import WhisperModel
import os
import yt_dlp
import sys
from dotenv import load_dotenv

load_dotenv()
mcp = FastMCP("PodcastSummarizer")

def download_audio(url, filename="podcast_audio"):
    print("[SERVER] Downloading with yt_dlp...", flush=True)
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': f"{filename}.%(ext)s",
        'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3'}],
        'quiet': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return f"{filename}.mp3"

@mcp.tool()
def ping() -> str:
    print("[SERVER] ping tool registered & called.", flush=True)
    return "pong"

@mcp.tool()
def summarize_podcast(url: str) -> str:
    print(f"[SERVER] summarize_podcast called with URL: {url}", flush=True)
    whisper_model = WhisperModel("small", device="cpu")
    groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    audio_file = download_audio(url)
    print(f"[SERVER] Audio downloaded to: {audio_file}", flush=True)

    segments, info = whisper_model.transcribe(audio_file, beam_size=5)
    transcript = " ".join([s.text for s in segments])
    lang = info.language
    print(f"[SERVER] Transcription done. Detected: {lang}", flush=True)

    prompt = f"""
    The following transcript is in '{lang}'.
    Summarize it in English. Give a short 5-point summary.

    Transcript:
    {transcript[:4000]}
    """
    completion = groq_client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[{"role": "user", "content": prompt}]
    )
    content = completion.choices[0].message.content
    summary = content.strip() if content else ""

    return f"✅ Podcast Summary (Lang: {lang}):\n\n{summary}"

if __name__ == "__main__":
    print("[SERVER] MCP server starting, tools should register now...", flush=True)
    mcp.run()
