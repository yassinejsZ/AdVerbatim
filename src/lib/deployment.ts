export const currentContractSourceHash = "cb5b0b83c952baec0af6491d3b6a55784a03cc8efc6453eafe6f84e108c33247";
const deployedSourceHash = "cb5b0b83c952baec0af6491d3b6a55784a03cc8efc6453eafe6f84e108c33247";
const explorerBaseUrl = "https://explorer-studio.genlayer.com";

export const deploymentMatchesSource = deployedSourceHash === currentContractSourceHash;
export const contractAddress = "0x1682b9810Ac63d3aa7266A6f824B9Ba2BA6924F3" as `0x${string}`;
export const contractExplorerUrl = `${explorerBaseUrl}/address/${contractAddress}`;
