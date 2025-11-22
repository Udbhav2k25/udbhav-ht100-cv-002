import { useState } from "react";
import "./App.css";

export default function App() {
	const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
	const [selectedImage, setSelectedImage] = useState(null);
	const [results, setResults] = useState([]);
	const [loading, setLoading] = useState(false);

	const handleUpload = async (e) => {
		const file = e.target.files[0];
		if (!file) return;

		setSelectedImage(URL.createObjectURL(file));
		setLoading(true);
		setResults([]);

		const form = new FormData();
		form.append("file", file);

		try {
			const res = await fetch(`${API}/search?k=5`, {
				method: "POST",
				body: form,
			});
			if (!res.ok) throw new Error(`HTTP ${res.status}`);
			const data = await res.json();
			setResults(data.results || []);
		} catch (err) {
			console.error("Search failed", err);
			alert("Search failed — check console for details");
		} finally {
			setLoading(false);
		}
	};

	return (
		<div className="container">
			<header className="header">
				<h1>PeTrack 🐾</h1>
				<p>Upload a photo to find similar pets in our database.</p>
			</header>

			<div className="upload-section">
				<div className="file-input-wrapper">
					<label className="file-input-label">
						<svg
							width="20"
							height="20"
							viewBox="0 0 24 24"
							fill="none"
							stroke="currentColor"
							strokeWidth="2"
							strokeLinecap="round"
							strokeLinejoin="round">
							<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
							<polyline points="17 8 12 3 7 8" />
							<line x1="12" y1="3" x2="12" y2="15" />
						</svg>
						Upload Photo
						<input
							type="file"
							accept="image/*"
							onChange={handleUpload}
							className="file-input"
						/>
					</label>
				</div>

				{selectedImage && (
					<div className="preview-container">
						<img src={selectedImage} alt="Query" className="preview-image" />
					</div>
				)}
			</div>

			{loading && <div className="loading-spinner"></div>}

			{results.length > 0 && (
				<div className="results-section">
					<h3 className="section-title">
						<svg
							width="24"
							height="24"
							viewBox="0 0 24 24"
							fill="none"
							stroke="currentColor"
							strokeWidth="2"
							strokeLinecap="round"
							strokeLinejoin="round">
							<circle cx="11" cy="11" r="8" />
							<line x1="21" y1="21" x2="16.65" y2="16.65" />
						</svg>
						Top Matches
					</h3>
					<div className="results-grid">
						{results.map((r, i) => (
							<div key={i} className="result-card">
								<div className="result-image-container">
									<img
										src={`${API}/static/${encodeURIComponent(r.file)}`}
										alt={r.file}
										className="result-image"
									/>
								</div>
								<div className="result-info">
									<div className="result-filename" title={r.file}>
										{r.file}
									</div>
									<div className="result-score">
										<span>Similarity</span>
										<span className="score-badge">
											{(Number(r.score) * 100).toFixed(1)}%
										</span>
									</div>
								</div>
							</div>
						))}
					</div>
				</div>
			)}
		</div>
	);
}
