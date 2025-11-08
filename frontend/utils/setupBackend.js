const { spawnSync } = require("child_process");
const path = require("path");
const fs = require("fs");

function ensurePython() {
  const pythonCmd = process.platform === "win32" ? "python" : "python3";
  const test = spawnSync(pythonCmd, ["--version"]);
  if (test.status === 0) return pythonCmd;

  console.log("⚙️ Python not found, installing Miniconda…");
  const minicondaUrl =
    process.platform === "darwin"
      ? "https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-arm64.sh"
      : process.platform === "win32"
      ? "https://repo.anaconda.com/miniconda/Miniconda3-latest-Windows-x86_64.exe"
      : "https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh";

  const installerPath = path.join(__dirname, "miniconda-installer");
  spawnSync("curl", ["-L", "-o", installerPath, minicondaUrl]);
  spawnSync("bash", [installerPath, "-b", "-p", path.join(__dirname, "miniconda")]);

  const pythonPath = path.join(__dirname, "miniconda", "bin", "python3");
  return fs.existsSync(pythonPath) ? pythonPath : pythonCmd;
}

function installDeps(pythonCmd) {
  const backendPath = path.join(__dirname, "../../backend");
  console.log("📦 Installing backend dependencies…");
  spawnSync(pythonCmd, ["-m", "pip", "install", "-r", "requirements.txt"], {
    cwd: backendPath,
    stdio: "inherit",
  });
}

module.exports = { ensurePython, installDeps };
