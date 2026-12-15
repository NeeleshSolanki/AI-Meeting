import os
from datetime import datetime
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

from src.state import TwinControlState
from src.memory_store import ClientMemoryVault
from src.brain import DigitalTwinBrain
from src.stt_whisper import HinglishTranscriber
from src.voice_clone import MacM3VoiceCloner
from src.avatar_window import VirtualAvatarRenderer
from src.control_server import start_control_server
from src.audio_listener import record_until_silence

console = Console()


def save_notes(notes_md: str, client_id: str) -> str:
    os.makedirs("outputs/notes", exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = f"outputs/notes/{client_id}_{ts}.md"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(notes_md)
    return filepath


def run():
    load_dotenv()
    your_name = os.getenv("YOUR_NAME", "Anushka")
    client_id = os.getenv("CLIENT_ID", "default_client")
    audience_mode = os.getenv("AUDIENCE_MODE", "client")
    voice_path = os.getenv("VOICE_SAMPLE_PATH", "data/voice_samples/my_voice.wav")
    face_path = os.getenv("FACE_REF_PATH", "data/face_reference/my_face.mp4")
    in_dev = os.getenv("INPUT_DEVICE_NAME", "")
    out_dev = os.getenv("OUTPUT_DEVICE_NAME", "")
    port = int(os.getenv("CONTROL_PORT", "8765"))

    state = TwinControlState(client_id=client_id, audience_mode=audience_mode)
    state.status_text = "ACTIVE IN CALL"
    start_control_server(state, port=port)

    console.print(Panel.fit(
        f"[bold cyan]Hinglish Digital Twin Full System (Mac M3)[/bold cyan]\n"
        f"Persona: [green]{your_name}[/green] | Client Vault: [yellow]{client_id}[/yellow]\n"
        f"Live Control Console: [underline]http://127.0.0.1:{port}[/underline]\n"
        f"Press [bold]Ctrl+C[/bold] anytime to end the meeting & generate notes.",
        title="DIGITAL TWIN ONLINE"
    ))

    vault = ClientMemoryVault()
    brain = DigitalTwinBrain(your_name=your_name, vault=vault)
    transcriber = HinglishTranscriber()
    cloner = MacM3VoiceCloner(voice_sample_path=voice_path)

    use_avatar = input("Enable Avatar Window for OBS Virtual Camera? [y/N]: ").strip().lower() == "y"
    avatar = None
    if use_avatar:
        avatar = VirtualAvatarRenderer(face_ref_path=face_path, state=state)
        avatar.start()

    mode = input("Select mode -> [1] Shadow Text Test  [2] Live Voice Call: ").strip()

    try:
        while True:
            if state.is_paused:
                input("\n[PAUSED - HUMAN TAKEOVER] Press Enter in terminal or click Resume in browser...")
                state.toggle_pause(False)

            if mode == "1":
                speaker_text = input("\nClient says: ").strip()
                if not speaker_text:
                    continue
                if speaker_text.lower() in ("exit", "quit", "bye"):
                    break
            else:
                console.print("[dim]Listening to meeting audio...[/dim]")
                audio = record_until_silence(input_device_name=in_dev or None, state=state)
                if audio.size == 0:
                    continue
                speaker_text = transcriber.transcribe_audio(audio)
                if not speaker_text:
                    continue
                console.print(f"[bold yellow]Client:[/bold yellow] {speaker_text}")

            reply, risk = brain.generate_reply(
                speaker_text,
                client_id=state.client_id,
                audience_mode=state.audience_mode,
            )
            state.add_log("Client", speaker_text, risk)
            state.add_log(f"{your_name} (Twin)", reply, "GREEN")

            console.print(f"[bold green]{your_name} (Twin):[/bold green] {reply}")
            cloner.speak(reply, output_device=out_dev or None, avatar_window=avatar)

    except KeyboardInterrupt:
        console.print("\n[bold cyan]Ending meeting & generating structured notes...[/bold cyan]")
    finally:
        if avatar:
            avatar.stop()

    notes = brain.generate_post_meeting_notes(state.client_id)
    note_file = save_notes(notes, state.client_id)
    console.print(Panel(notes, title=f"Saved Notes -> {note_file}"))


if __name__ == "__main__":
    run()
