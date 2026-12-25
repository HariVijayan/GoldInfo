import { Menu, X } from "lucide-react";
import { useRef, type ReactNode } from "react";
import { tr, useLanguage } from "../../i18n/translate";

/**
 * The hamburger button and the drawer it opens from the right. A modal
 * <dialog> gives the focus trap, the Escape key and the inert page for free.
 */
export function HeaderMenu({ children }: { children: ReactNode }) {
  useLanguage();
  const drawerRef = useRef<HTMLDialogElement>(null);
  const close = () => drawerRef.current?.close();

  return (
    <>
      <button
        type="button"
        className="menu-button"
        aria-label={tr("menu.open")}
        aria-haspopup="dialog"
        onClick={() => drawerRef.current?.showModal()}
      >
        <Menu aria-hidden="true" />
      </button>
      {/* A click on the dialog itself, not its content, is a click on the backdrop. */}
      <dialog
        ref={drawerRef}
        className="drawer"
        aria-label={tr("menu.title")}
        onClick={(event) => event.target === event.currentTarget && close()}
      >
        <div className="drawer-body">
          <div className="drawer-header">
            <h2>{tr("menu.title")}</h2>
            <button type="button" className="menu-button" aria-label={tr("menu.close")} onClick={close}>
              <X aria-hidden="true" />
            </button>
          </div>
          {children}
        </div>
      </dialog>
    </>
  );
}
