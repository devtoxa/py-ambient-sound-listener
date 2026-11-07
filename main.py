import tkinter as tk
from tkinter import ttk, messagebox
import sounddevice as sd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sys


# --- 1단계: 장치 선택 및 샘플레이트 설정 GUI 창 ---
class DeviceSelectApp:
    def __init__(self, root):
        self.root = root
        self.root.title("오디오 장치 및 샘플레이트 선택")
        self.root.geometry("580x420")
        self.root.resizable(True, True)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.in_devs, self.out_devs = self.get_devices()

        self.selected_in_idx = None
        self.selected_out_idx = None
        self.selected_samplerate = 44100

        self.create_widgets()

    def get_devices(self):
        devices = sd.query_devices()
        in_devs = []
        out_devs = []
        for idx, dev in enumerate(devices):
            if dev["max_input_channels"] > 0:
                in_devs.append((idx, dev["name"], dev["default_samplerate"]))
            if dev["max_output_channels"] > 0:
                out_devs.append((idx, dev["name"], dev["default_samplerate"]))
        return in_devs, out_devs

    def create_widgets(self):
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)

        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.grid(row=0, column=0, sticky="nsew")

        main_frame.rowconfigure(5, weight=1)
        main_frame.columnconfigure(0, weight=1)

        lbl_title = tk.Label(
            main_frame,
            text="오디오 장치 및 샘플레이트 설정",
            font=("Arial", 13, "bold"),
        )
        lbl_title.grid(row=0, column=0, pady=(0, 20), sticky="w")

        # 입력 장치 선택 프레임
        frame_in = tk.Frame(main_frame)
        frame_in.grid(row=1, column=0, sticky="ew", pady=8)
        frame_in.columnconfigure(1, weight=1)

        tk.Label(frame_in, text="마이크 (입력):", width=14, anchor="w").grid(
            row=0, column=0, sticky="w"
        )
        self.in_names = [f"[{idx}] {name}" for idx, name, _ in self.in_devs]
        self.combo_in = ttk.Combobox(frame_in, values=self.in_names, state="readonly")
        if self.in_names:
            self.combo_in.current(0)
            self.combo_in.bind("<<ComboboxSelected>>", self.sync_samplerate)
        self.combo_in.grid(row=0, column=1, sticky="ew", padx=5)

        # 출력 장치 선택 프레임
        frame_out = tk.Frame(main_frame)
        frame_out.grid(row=2, column=0, sticky="ew", pady=8)
        frame_out.columnconfigure(1, weight=1)

        tk.Label(frame_out, text="스피커 (출력):", width=14, anchor="w").grid(
            row=0, column=0, sticky="w"
        )
        self.out_names = [f"[{idx}] {name}" for idx, name, _ in self.out_devs]
        self.combo_out = ttk.Combobox(
            frame_out, values=self.out_names, state="readonly"
        )
        if self.out_names:
            self.combo_out.current(0)
        self.combo_out.grid(row=0, column=1, sticky="ew", padx=5)

        # 샘플레이트(Hz) 선택 프레임
        frame_sr = tk.Frame(main_frame)
        frame_sr.grid(row=3, column=0, sticky="ew", pady=8)
        frame_sr.columnconfigure(1, weight=1)

        tk.Label(frame_sr, text="샘플레이트 (Hz):", width=14, anchor="w").grid(
            row=0, column=0, sticky="w"
        )
        self.samplerates = [
            "44100 Hz (CD 음질)",
            "48000 Hz (기본/영상)",
            "96000 Hz (고음질)",
        ]
        self.combo_sr = ttk.Combobox(
            frame_sr, values=self.samplerates, state="readonly"
        )
        self.combo_sr.current(1)  # 기본 48000Hz 선택 (대다수 장치 기본값)
        self.combo_sr.grid(row=0, column=1, sticky="ew", padx=5)

        # 장치 기본값 동기화 버튼
        btn_sync = tk.Button(
            main_frame,
            text="장치 기본 샘플레이트 자동 동기화",
            bg="#2196F3",
            fg="white",
            font=("Arial", 9, "bold"),
            command=self.sync_samplerate,
        )
        btn_sync.grid(row=4, column=0, sticky="ew", pady=(5, 15))

        # 시작 버튼
        btn_start = tk.Button(
            main_frame,
            text="패스스루 및 파형 시작",
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold"),
            command=self.on_start,
        )
        btn_start.grid(row=5, column=0, sticky="ew", ipady=5)

        # 초기 실행 시 장치 기본값 반영
        self.sync_samplerate()

    def sync_samplerate(self, event=None):
        if not self.in_devs:
            return
        in_sel = self.combo_in.current()
        if in_sel >= 0 and in_sel < len(self.in_devs):
            dev_default_sr = int(self.in_devs[in_sel][2])
            # 목록 중 일치하는 항목이 있으면 자동 선택
            for i, sr_str in enumerate(self.samplerates):
                if str(dev_default_sr) in sr_str:
                    self.combo_sr.current(i)
                    break

    def on_start(self):
        if not self.in_devs or not self.out_devs:
            messagebox.showerror("오류", "사용 가능한 오디오 장치가 없습니다.")
            return

        in_selection = self.combo_in.current()
        out_selection = self.combo_out.current()

        self.selected_in_idx = self.in_devs[in_selection][0]
        self.selected_out_idx = self.out_devs[out_selection][0]

        # 선택된 샘플레이트 문자열에서 숫자만 추출
        sr_text = self.combo_sr.get()
        if "44100" in sr_text:
            self.selected_samplerate = 44100
        elif "48000" in sr_text:
            self.selected_samplerate = 48000
        elif "96000" in sr_text:
            self.selected_samplerate = 96000
        else:
            self.selected_samplerate = 44100

        self.root.destroy()

    def on_close(self):
        self.root.destroy()
        sys.exit(0)


# --- 2단계: 실시간 패스스루 + 파형 모니터링 + 이펙터 선택 창 ---
class AudioVisualizerApp:
    def __init__(self, root, in_idx, out_idx, samplerate):
        self.root = root
        self.root.title(f"실시간 주변 소리 듣기 & 이펙터 (샘플레이트: {samplerate}Hz)")
        self.root.geometry("1200x550")
        self.root.resizable(True, True)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.in_idx = in_idx
        self.out_idx = out_idx
        self.samplerate = samplerate
        self.is_closing = False

        self.buffer_size = 256
        self.audio_data = np.zeros(self.buffer_size, dtype=np.float32)

        # 메인 레이아웃 구성
        control_frame = tk.Frame(self.root, bg="#f0f0f0", height=60)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        tk.Label(
            control_frame,
            text="🎙️ 음성 이펙터 선택:",
            font=("Arial", 11, "bold"),
            bg="#f0f0f0",
        ).pack(side=tk.LEFT, padx=5)

        self.effects = [
            "원본 (Normal)",
            "목소리 굵게 (Pitch Down)",
            "목소리 얇게 (Pitch Up)",
            "로봇 목소리 (Robot)",
            "메아리 (Echo)",
        ]
        self.effect_combo = ttk.Combobox(
            control_frame,
            values=self.effects,
            state="readonly",
            width=25,
            font=("Arial", 10),
        )
        self.effect_combo.current(0)
        self.effect_combo.pack(side=tk.LEFT, padx=10)

        # Matplotlib 그래프 설정
        self.fig, self.ax = plt.subplots(figsize=(10, 4))
        (self.line,) = self.ax.plot(np.zeros(self.buffer_size), color="cyan")
        self.ax.set_title(f"Real-time Audio Waveform ({self.samplerate}Hz)")
        self.ax.set_ylim(-1.0, 1.0)
        self.ax.set_xlim(0, self.buffer_size)
        self.ax.set_facecolor("black")
        self.fig.patch.set_facecolor("#2e2e2e")
        self.ax.tick_params(colors="white")
        self.ax.xaxis.label.set_color("white")
        self.ax.yaxis.label.set_color("white")

        self.fig.tight_layout()

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)

        # 에코를 위한 지연 버퍼 (샘플레이트 기준 1초 분량)
        self.delay_buffer = np.zeros(self.samplerate, dtype=np.float32)
        self.delay_index = 0

        # 오디오 스트림 시작
        try:
            self.stream = sd.Stream(
                device=(self.in_idx, self.out_idx),
                channels=1,
                samplerate=self.samplerate,
                blocksize=self.buffer_size,
                latency="low",
                callback=self.audio_callback,
            )
            self.stream.start()
        except Exception as e:
            messagebox.showerror(
                "오디오 스트림 오류", f"장치를 여는 중 오류가 발생했습니다:\n{e}"
            )

        self.update_plot()

    def audio_callback(self, indata, outdata, frames, time_info, status):
        if self.is_closing:
            return

        current_effect = self.effect_combo.get()
        processed = indata[:, 0].copy()

        # 이펙터 알고리즘 적용
        if "목소리 굵게" in current_effect:
            processed = np.interp(
                np.linspace(0, len(processed), int(len(processed) * 1.2)),
                np.arange(len(processed)),
                processed,
            )
            processed = np.resize(processed, len(indata))

        elif "목소리 얇게" in current_effect:
            processed = np.interp(
                np.linspace(0, len(processed), int(len(processed) * 0.8)),
                np.arange(len(processed)),
                processed,
            )
            processed = np.resize(processed, len(indata))

        elif "로봇" in current_effect:
            t = np.arange(len(processed)) / float(self.samplerate)
            modulator = np.sin(2 * np.pi * 50 * t)
            processed = processed * modulator

        elif "메아리" in current_effect:
            delay_samples = int(self.samplerate * 0.25)  # 0.25초 지연
            output = np.zeros_like(processed)
            for i in range(len(processed)):
                delayed_idx = (self.delay_index + i - delay_samples) % len(
                    self.delay_buffer
                )
                val = processed[i] + 0.5 * self.delay_buffer[delayed_idx]
                self.delay_buffer[(self.delay_index + i) % len(self.delay_buffer)] = val
                output[i] = val
            self.delay_index = (self.delay_index + len(processed)) % len(
                self.delay_buffer
            )
            processed = output

        self.audio_data = processed.copy()
        outdata[:, 0] = processed

    def update_plot(self):
        if self.is_closing:
            return
        if len(self.audio_data) > 0:
            self.line.set_xdata(np.arange(len(self.audio_data)))
            self.line.set_ydata(self.audio_data)
            self.ax.set_xlim(0, len(self.audio_data))
            self.canvas.draw()

        self.root.after(15, self.update_plot)

    def on_close(self):
        self.is_closing = True
        try:
            if hasattr(self, "stream") and self.stream.active:
                self.stream.stop()
                self.stream.close()
        except Exception:
            pass

        self.root.destroy()
        sys.exit(0)


# --- 메인 실행 흐름 ---
if __name__ == "__main__":
    root_sel = tk.Tk()
    app_sel = DeviceSelectApp(root_sel)
    root_sel.mainloop()

    if app_sel.selected_in_idx is not None and app_sel.selected_out_idx is not None:
        print(
            f"선택된 마이크 ID: {app_sel.selected_in_idx}, 스피커 ID: {app_sel.selected_out_idx}, 샘플레이트: {app_sel.selected_samplerate}Hz"
        )
        root_vis = tk.Tk()
        app_vis = AudioVisualizerApp(
            root_vis,
            app_sel.selected_in_idx,
            app_sel.selected_out_idx,
            app_sel.selected_samplerate,
        )
        root_vis.mainloop()
    else:
        print("장치 선택이 취소되었습니다.")
