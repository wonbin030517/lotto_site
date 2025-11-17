# lotto/views.py
import random
from django.shortcuts import render, redirect
from django.db.models import Count
from .models import LottoTicket, LottoDraw

def index(request):
    """
    사용자 메인 페이지: 로또 구매(POST) 및 현재 상태(GET) 표시
    """
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'auto':
            playerlist = []
            while len(playerlist) < 6:
                num = random.randrange(1, 46)
                if num not in playerlist:
                    playerlist.append(num)
            
            numbers_str = ",".join(map(str, sorted(playerlist)))
            
            LottoTicket.objects.create(
                numbers=numbers_str,
                draw=None,  # 추첨 전
                rank=0
            )

        elif action == 'manual':

            try:
                manual_nums = []
                for i in range(1, 7):
                    num_str = request.POST.get(f'num{i}')
                    if not num_str:
                        raise ValueError("6개 번호를 모두 입력해야 합니다.")
                    
                    num = int(num_str)
                    if not (1 <= num <= 45):
                        raise ValueError("번호는 1~45 사이여야 합니다.")
                    if num in manual_nums:
                        raise ValueError("번호가 중복되었습니다.")
                    
                    manual_nums.append(num)

                numbers_str = ",".join(map(str, sorted(manual_nums)))
                
                LottoTicket.objects.create(
                    numbers=numbers_str, 
                    draw=None, 
                    rank=0
                )
            except ValueError as e:
                pass 
        return redirect('index')
    
    pending_count = LottoTicket.objects.filter(draw=None).count()

    last_draw = LottoDraw.objects.order_by('-draw_date').first()
    rank_counts = {}
    if last_draw:
        # 최근 추첨에 연결된 티켓들의 등급(rank)별로 개수를 셉니다.
        results = LottoTicket.objects.filter(draw=last_draw).values('rank').annotate(count=Count('rank'))
        # {1: 1, 2: 5, 3: 10, ... -1: 100} 같은 딕셔너리로 변환
        rank_counts = {item['rank']: item['count'] for item in results}

    context = {
        'pending_count': pending_count,
        'last_draw': last_draw,
        'rank_1': rank_counts.get(1, 0),
        'rank_2': rank_counts.get(2, 0),
        'rank_3': rank_counts.get(3, 0),
        'rank_4': rank_counts.get(4, 0),
        'rank_5': rank_counts.get(5, 0),
        'rank_fail': rank_counts.get(-1, 0),
    }
    return render(request, 'lotto/index.html', context)

def admin_draw(request):
    """
    관리자 추첨 페이지: 추첨 실행(POST) 및 현재 판매량(GET) 표시
    """
    
    if request.method == 'POST':
        
        winnum = []
        while len(winnum) < 6:
            a = random.randrange(1, 46)
            if a not in winnum:
                winnum.append(a)
        
        bonus = random.randrange(1, 46)
        while bonus in winnum:
            bonus = random.randrange(1, 46)
        
        win = sorted(winnum)
        win_numbers_str = ",".join(map(str, win))

        new_draw = LottoDraw.objects.create(numbers=win_numbers_str, bonus=bonus)

        pending_tickets = LottoTicket.objects.filter(draw=None)

        ranks_summary = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 'fail': 0}
        
        win_nums_set = set(win)

        for ticket in pending_tickets:
            ticket_nums_set = set(map(int, ticket.numbers.split(',')))
            
            count = len(ticket_nums_set.intersection(win_nums_set))
            
            rank = -1 # 낙첨 (기본값)
            if count == 6:
                rank = 1
            elif count == 5:
                if bonus in ticket_nums_set:
                    rank = 2
                else:
                    rank = 3
            elif count == 4:
                rank = 4
            elif count == 3:
                rank = 5

            ticket.draw = new_draw 
            ticket.rank = rank
            ticket.save()

            if rank > 0:
                ranks_summary[rank] += 1
            else:
                ranks_summary['fail'] += 1

        request.session['draw_results'] = ranks_summary
        request.session['total_sold'] = pending_tickets.count()
        request.session['win_info'] = f"{win_numbers_str} + {bonus}"
        
        return redirect('admin_results')

    pending_count = LottoTicket.objects.filter(draw=None).count()
    
    context = {
        'pending_count': pending_count
    }
    return render(request, 'lotto/admin_draw.html', context)


def admin_results(request):
    """
    관리자 추첨 결과 리포트 페이지
    """
    results = request.session.get('draw_results', None)
    
    if not results:
        return redirect('admin_draw')

    context = {
        'results': results,
        'total_sold': request.session.get('total_sold', 0),
        'win_info': request.session.get('win_info', ''),
    }
    
    request.session.pop('draw_results', None)
    request.session.pop('total_sold', None)
    request.session.pop('win_info', None)
    
    return render(request, 'lotto/admin_results.html', context)
