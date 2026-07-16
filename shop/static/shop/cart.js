// カートの −／＋／削除ボタンを、ページ再読み込みなしで動かす（AJAX）

// ページ内のどのフォーム送信でも、まずここで受け取る（イベント委譲）
document.addEventListener("submit", function (event) {
  const form = event.target;

  // js-cart-form クラスが付いたフォームだけを対象にする
  if (!form.classList.contains("js-cart-form")) {
    return;
  }

  // 通常のフォーム送信（＝ページ全体の再読み込み）を止める
  event.preventDefault();

  // サーバーへ非同期で送信する
  fetch(form.action, {
    method: "POST",
    body: new FormData(form), // csrfトークンもこの中に含まれる
    headers: { "X-Requested-With": "XMLHttpRequest" }, // 「AJAXですよ」の目印
  })
    .then(function (response) {
      return response.json(); // サーバーから返ったJSONを取り出す
    })
    .then(function (data) {
      updateView(form, data); // 返ってきた値で画面を一部だけ書き換える
    });
});

// サーバーから返った data を使って、画面の必要な部分だけ更新する
function updateView(form, data) {
  const itemId = form.dataset.itemId;

  // ① 数量の表示を更新
  document
    .querySelectorAll('.qty-value[data-item-id="' + itemId + '"]')
    .forEach(function (el) {
      el.textContent = data.quantity;
    });

  // ② カート画面：この商品の小計を更新
  const itemTotal = document.querySelector(
    '.item-total[data-item-id="' + itemId + '"]',
  );
  if (itemTotal) {
    itemTotal.textContent = data.item_total + "円";
  }

  // ③ カート画面：全体の合計を更新
  const cartTotal = document.getElementById("cart-total");
  if (cartTotal) {
    cartTotal.textContent = "合計: " + data.cart_total + "円";
  }

  // ④ ヘッダーのカート個数バッジを更新
  const badge = document.getElementById("cart-count");
  if (badge) {
    badge.textContent = data.cart_count;
    badge.classList.toggle("hidden", data.cart_count === 0);
  }

  // ⑤ 0個になったら、カート画面のその行を消す
  if (data.removed) {
    const row = document.querySelector('tr[data-item-id="' + itemId + '"]');
    if (row) {
      row.remove();
    }
  }

  // ⑥ カート画面が空になったら「レジに進む」を隠し「空です」を表示
  if (cartTotal && data.cart_count === 0) {
    const actions = document.querySelector(".total + .actions");
    if (actions) {
      actions.style.display = "none";
    }
    const tbody = document.querySelector(".cart-table tbody");
    if (tbody && !tbody.querySelector(".cart-empty-row")) {
      const tr = document.createElement("tr");
      tr.className = "cart-empty-row";
      tr.innerHTML = '<td colspan="5">カートは空です。</td>';
      tbody.appendChild(tr);
    }
  }
}
