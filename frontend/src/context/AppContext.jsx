import { createContext, useState } from "react";

export const AppContext = createContext();

export function AppProvider({ children }) {

    const [uploadedFiles, setUploadedFiles] = useState([]);

    const [selectedFile, setSelectedFile] = useState("");

    const [history, setHistory] = useState([]);

    return (

        <AppContext.Provider
            value={{
                uploadedFiles,
                setUploadedFiles,

                selectedFile,
                setSelectedFile,

                history,
                setHistory
            }}
        >

            {children}

        </AppContext.Provider>

    );

}