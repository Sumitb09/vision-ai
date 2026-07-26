export const validateFile = (file: File, accepted: readonly string[], maxBytes = 10_000_000): string | null => {
  if (!accepted.includes(file.type)) return `Unsupported file type: ${file.type || "unknown"}`;
  if (file.size > maxBytes) return `File must be smaller than ${(maxBytes / 1_000_000).toFixed(0)} MB`;
  return null;
};

export const toBase64 = (file: Blob) => new Promise<string>((resolve, reject) => { const reader = new FileReader(); reader.onload = () => resolve(String(reader.result)); reader.onerror = reject; reader.readAsDataURL(file); });

export const compressImage = async (file: File, maxWidth = 1600): Promise<File> => {
  const image = new Image(); image.src = URL.createObjectURL(file);
  await new Promise<void>((resolve, reject) => { image.onload = () => resolve(); image.onerror = () => reject(new Error("Invalid image")); });
  const scale = Math.min(1, maxWidth / image.width); const canvas = document.createElement("canvas"); canvas.width = image.width * scale; canvas.height = image.height * scale;
  canvas.getContext("2d")?.drawImage(image, 0, 0, canvas.width, canvas.height); URL.revokeObjectURL(image.src);
  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.9));
  if (!blob) throw new Error("Image compression failed"); return new File([blob], `${file.name.replace(/\.[^.]+$/, "")}.jpg`, { type: "image/jpeg" });
};
