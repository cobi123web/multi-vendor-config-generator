function copyConfig() {
    const configText = document.getElementById('config-content').innerText;
    navigator.clipboard.writeText(configText).then(() => alert('Configuration copied to clipboard!'));
}