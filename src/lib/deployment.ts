import deployment from "../../deployment.json";

export const currentContractSourceHash = "bad7341bbc82fce196351564318e7dd01898782c821556387bcbeae0e323e030";
export const deploymentMatchesSource = deployment.sourceHash === currentContractSourceHash;
export const contractAddress = (deploymentMatchesSource ? deployment.contractAddress : "") as `0x${string}` | "";
export const contractExplorerUrl = contractAddress ? `${deployment.explorerBaseUrl}/address/${contractAddress}` : deployment.explorerBaseUrl;
