import { useState, useContext, useRef } from "react";
import api from "../services/api";
import { AppContext } from "../context/AppContext";

function Upload() {

    const {
        uploadedFiles,
        setUploadedFiles,
        setSelectedFile
    } = useContext(AppContext);

    const fileRef = useRef(null);
    const inputRef = useRef(null);

    const [selectedFileName, setSelectedFileName] = useState("");
    const [fileSize, setFileSize] = useState(0);

    const [message, setMessage] = useState("");
    const [uploading, setUploading] = useState(false);

    const handleFile = (e) => {

        const selected = e.target.files[0];

        if (!selected) return;

        fileRef.current = selected;

        setSelectedFileName(selected.name);

        setFileSize(selected.size);

        setMessage("");
    };

    const removeFile = () => {

        fileRef.current = null;

        setSelectedFileName("");

        setFileSize(0);

        setMessage("");

        if (inputRef.current) {
            inputRef.current.value = "";
        }
    };

    const uploadFile = async () => {

        if (!fileRef.current) {

            setMessage("⚠ Please select a PDF.");

            return;
        }

        try {

            setUploading(true);

            const formData = new FormData();

            formData.append("file", fileRef.current);

            const response = await api.post(
                "/upload",
                formData,
                {
                    headers: {
                        "Content-Type": "multipart/form-data"
                    }
                }
            );

            console.log("Upload Success:", response.data);

            // Prevent duplicate PDFs
            setUploadedFiles(prev => {

                if (prev.includes(response.data.filename)) {
                    return prev;
                }

                return [
                    ...prev,
                    response.data.filename
                ];
            });

            // Automatically select uploaded PDF
            setSelectedFile(response.data.filename);

            setMessage(
                `✅ Upload Successful

📄 ${response.data.filename}

📝 Characters : ${response.data.characters}

📚 Chunks : ${response.data.chunks}`
            );

            fileRef.current = null;

            setSelectedFileName("");

            setFileSize(0);

            if (inputRef.current) {
                inputRef.current.value = "";
            }

        }
        catch (err) {

            console.error(err);

            if (err.response) {

                console.log(err.response.data);

                setMessage(
                    `❌ ${JSON.stringify(err.response.data)}`
                );

            }
            else {

                setMessage("❌ Upload Failed");
            }

        }
        finally {

            setUploading(false);

        }
    };

    return (

        <div>

<h2
style={{
fontSize:"30px",
marginBottom:"20px",
textAlign:"center"
}}
>

📄 Upload Your PDF

</h2>

<p
style={{
textAlign:"center",
color:"#94a3b8"
}}
>

Upload one or more PDF documents to start asking AI-powered questions.

</p>

            <input
                ref={inputRef}
                type="file"
                accept=".pdf"
                onChange={handleFile}
            />

            {selectedFileName && (

                <div
                    style={{
                        marginTop: "20px",
                        background: "#0f172a",
                        padding: "15px",
                        borderRadius: "10px"
                    }}
                >

                    <p>

                        <strong>File :</strong>

                        {" "}

                        {selectedFileName}

                    </p>

                    <p>

                        <strong>Size :</strong>

                        {" "}

                        {(fileSize / 1024).toFixed(2)}

                        {" KB"}

                    </p>

                    <button
                        onClick={removeFile}
                        style={{
                            marginTop: "10px",
                            background: "#dc2626",
                            color: "white",
                            border: "none",
                            padding: "8px 14px",
                            borderRadius: "8px",
                            cursor: "pointer"
                        }}
                    >
                        Remove File
                    </button>

                </div>

            )}

            <button
                onClick={uploadFile}
                disabled={uploading}
                style={{
                    marginTop: "20px",
                    width: "100%",
                    padding: "14px",
                    border: "none",
                    borderRadius: "10px",
                    background: uploading
                        ? "#64748b"
                        : "#2563eb",
                    color: "white",
                    fontWeight: "bold",
                    cursor: "pointer"
                }}
            >

                {

                    uploading

                        ?

                        "Uploading..."

                        :

                        "📤 Upload PDF"

                }

            </button>

            {

                message && (

                    <div
                        style={{
                            marginTop: "20px",
                            whiteSpace: "pre-line",
                            color:
                                message.startsWith("✅")
                                    ? "#22c55e"
                                    : "#ef4444",
                            fontWeight: "bold"
                        }}
                    >

                        {message}

                    </div>

                )

            }

        </div>

    );

}

export default Upload;