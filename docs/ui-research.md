# UI Research

Short findings used to design every PetLedger screen.

## AI chat patterns

- Keep one conversation transcript: owner messages on one side, assistant messages on the other, newest at the bottom, auto-scrolled into view.
- Put one clear text box and a labelled Send button at the bottom; keep the composer visible and do not add extra settings or modes for the demo.
- Show a visible "Thinking..." indicator in the transcript while waiting for a reply, and disable Send until it finishes (visibility of system status).
- Show answers as plain text, readable without markdown rendering; keep assistant replies short.
- Tell the owner plainly when the assistant cannot answer: "Assistant is offline" for a connection failure, and a short notice when a data lookup failed.
- Let the owner send another question immediately after an error; never leave the composer stuck in a loading state.
- Give the reset action a confirmation step with a clear Cancel option, because clearing purchases cannot be undone.
- Start with a short assistant greeting that explains what can be asked, so the screen is never blank.

## Mobile-first shopping flows

- Lead with the product list: a simple, scannable grid of cards showing image, name and price; tapping a card opens the product page.
- Use one obvious primary action per screen: Continue on the name gate, Add to cart on a product, Buy on the cart, Change username on Account, Send on chat.
- Use a fixed, floating bottom navigation bar for the four buyer destinations: Shop, Cart, Orders, Account. Keep the active tab highlighted and show a count badge on Cart.
- Keep the cart summary close to the action: show each line item, quantity controls, a Remove action, and the total directly above the Buy button.
- Use clear empty states with a next step: empty cart links to Shop, empty orders explains that placed orders will appear there.
- After Buy, clear the cart, show a confirmation message, and take the buyer to Order history where the new order appears at the top.
- Keep the username gate to one field and one button; remember the username for later visits and let Account change it.
- Group order history by checkout timestamp, newest first, with item names, quantities and totals.

## HCI guidelines applied

- Nielsen #1 Visibility of system status: loading labels on buttons, "Thinking..." bubble in chat, active bottom tab, success and error messages after every action.
- Nielsen #2 Match the real world: plain labels such as "Add to cart", "Remove", "Buy", "Change username", "Reset demo data"; no technical jargon.
- Nielsen #3 User control and freedom: Cancel on destructive confirmation, Back to shop link on product page, change username available from Account.
- Nielsen #4 Consistency and standards: same header, bottom bar style, button style, card style, spacing scale, colours and feedback messages on buyer and owner screens.
- Nielsen #5 Error prevention: disable Buy when cart is empty, disable Send while waiting, require a non-empty name, confirm before clearing purchases, validate cart items on the server.
- Nielsen #6 Recognition rather than recall: visible bottom navigation with icon and text labels, cart count badge visible on every buyer screen, product price repeated in cart and order history.
- Nielsen #7 Flexibility and efficiency: Enter submits chat and gate forms; direct links between Shop, product, cart and orders.
- Nielsen #8 Aesthetic and minimalist design: flat colours, no gradients, no decorative clutter, only the information needed for the task.
- Nielsen #9 Help users recognise, diagnose and recover from errors: short plain error sentences with a next step, such as "Please enter your name." or "Could not place order. Please try again."
- Nielsen #10 Help and documentation: short inline hints on the chat welcome message and empty states; README covers setup.

## Touch, readability and layout

- Minimum 48px height and width for every button, tab, input and icon button, with about 8px spacing between adjacent targets (Material / WCAG guidance).
- Body text at least 16px; inputs at least 16px so mobile browsers do not zoom on focus.
- High-contrast text on flat backgrounds, aiming for WCAG AA 4.5:1 for normal text.
- Mobile-first layout with a centred maximum content width on large screens; do not stretch cards or forms edge to edge.
- Floating bottom navigation respects the phone safe area with `env(safe-area-inset-bottom)` and page content has bottom padding so nothing is hidden behind it.
- Icons always have a visible text label or an accessible name; icons are downloaded Material Icons SVGs, never loaded from a CDN.
- Respect reduced motion for the thinking indicator and keep animations short.

## Feedback language

- Loading: button text changes to "Saving..." / "Placing order..." / "Thinking..." with the control disabled.
- Success: short green-tinted inline message, e.g. "Added to cart.", "Order placed. Thank you!", "Purchases cleared."
- Error: short red-tinted inline message with a next step, e.g. "Please enter your name.", "Could not place order. Please try again.", "Assistant is offline".
- One shared feedback component style is used on every screen.

## Sources

- Nielsen Norman Group, 10 Usability Heuristics for User Interface Design: https://www.nngroup.com/articles/ten-usability-heuristics/
- Baymard Institute, Mobile App UX Trends and Checkout UX research: https://baymard.com/blog/mobile-app-ux-trends and https://baymard.com/research-articles/current-state-of-checkout-ux
- Material Design accessibility / touch target guidance (48dp minimum) and Apple HIG (44pt minimum), as summarised in mobile commerce UX guidance: https://yournextstore.com/blog/mobile-ecommerce-ux
- Eleken, AI usability principles: https://www.eleken.co/blog-posts/ai-usability-principles
- Designing AI Interfaces, processing/thinking indicators: https://dokumen.pub/designing-ai-interfaces-design-principles-for-creative-and-autonomous-ai-1.html
