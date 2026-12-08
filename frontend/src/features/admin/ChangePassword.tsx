"use client";

import { useCallback, useState } from "react";
import { Button } from "@/components/ui/Button";
import { Field } from "@/components/ui/Field";
import { changePassword } from "@/lib/api/admin";
import { ApiError } from "@/lib/api/client";

function PasswordInput({
  label,
  error,
  value,
  onChange,
  show,
  setShow,
}: {
  label: string;
  error?: string;
  value: string;
  onChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
  show: boolean;
  setShow: React.Dispatch<React.SetStateAction<boolean>>;
}) {
  return (
    <Field
      label={label}
      htmlFor={label.toLowerCase().replace(/\s/g, "-")}
      error={error}
    >
      <div className="flex items-start gap-2">
        <input
          type={show ? "text" : "password"}
          value={value}
          onChange={onChange}
          className="flex-1 bg-transparent border-0 outline-none text-white placeholder-silver-400"
          placeholder={label === "Current Password" ? "Enter current password" : label === "New Password" ? "Enter new password" : "Confirm new password"}
        />
        <button
          type="button"
          onClick={() => setShow(!show)}
          className="p-1 text-silver-400 hover:text-white transition-colors text-sm"
          aria-label="Show password"
        >
          {show ? "Hide" : "Show"}
        </button>
      </div>
      {value.length > 0 && (
        <p role="alert" className="text-xs text-silver-500">
          • Password characters are masked by default
        </p>
      )}
    </Field>
  );
}

export function ChangePasswordForm() {
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showCurrent, setShowCurrent] = useState(false);
  const [showNew, setShowNew] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const handleChangePassword = useCallback(
    async () => {
      if (!currentPassword || !newPassword || !confirmPassword) {
        window.alert("All fields are required.");
        return;
      }
      if (newPassword !== confirmPassword) {
        window.alert("New password and confirmation do not match.");
        return;
      }
      setSubmitting(true);
      try {
        await changePassword(currentPassword, newPassword, confirmPassword);
        window.alert("Your password has been changed successfully.");
        setCurrentPassword("");
        setNewPassword("");
        setConfirmPassword("");
      } catch (error) {
        const apiError = error as ApiError | unknown;
        if (apiError instanceof ApiError) {
          if (apiError.status === 400) {
            let detail = "Invalid current password or new password does not meet requirements.";
            if (typeof apiError.data === "string") {
              detail = apiError.data;
            } else if (typeof apiError.data === "object" && apiError.data !== null) {
              const data = apiError.data as object;
              const values = Object.values(data as Record<string, unknown>);
              if (values.length > 0) {
                detail = String(values[0]);
              }
            }
            window.alert("Password change failed: " + detail);
          } else if (apiError.status === 401) {
            window.alert("Your session has expired. Please sign in again.");
          } else {
            window.alert("An unexpected error occurred: " + (apiError.message || ""));
          }
        } else {
          window.alert("An unexpected error occurred.");
        }
      } finally {
        setSubmitting(false);
      }
    },
    [currentPassword, newPassword, confirmPassword],
  );

  return (
    <div className="space-y-6">
      <h2 className="font-display text-xl text-white">Change Password</h2>

      <PasswordInput
        label="Current Password"
        value={currentPassword}
        onChange={(e) => setCurrentPassword(e.target.value)}
        show={showCurrent}
        setShow={setShowCurrent}
      />

      <PasswordInput
        label="New Password"
        value={newPassword}
        onChange={(e) => setNewPassword(e.target.value)}
        show={showNew}
        setShow={setShowNew}
      />

      <PasswordInput
        label="Confirm New Password"
        value={confirmPassword}
        onChange={(e) => setConfirmPassword(e.target.value)}
        show={showNew}
        setShow={setShowNew}
      />

      <div>
        <Button
          loading={submitting}
          onClick={handleChangePassword}
          variant="primary"
          disabled={!currentPassword || !newPassword || !confirmPassword}
        >
          {submitting ? "Updating..." : "Change Password"}
        </Button>
      </div>
    </div>
  );
}