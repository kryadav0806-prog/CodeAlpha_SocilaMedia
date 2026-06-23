document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.comment-toggle').forEach(function (btn) {
        btn.addEventListener('click', function () {
            var targetId = btn.getAttribute('data-target');
            var section = document.getElementById(targetId);
            if (section) {
                section.classList.toggle('show');
                if (section.classList.contains('show')) {
                    var input = section.querySelector('input[name="content"]');
                    if (input) input.focus();
                }
            }
        });
    });

    document.querySelectorAll('.btn-action').forEach(function (btn) {
        btn.addEventListener('click', function () {
            btn.classList.add('pulse');
            setTimeout(function () { btn.classList.remove('pulse'); }, 300);
        });
    });
});
